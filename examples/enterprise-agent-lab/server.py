"""Loopback-only HTTP wrapper for the offline teaching service."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse
import importlib.util
import json
import os
from pathlib import Path
from agent_loop import OpenAIResponsesProvider, run_agent
from service import ConflictError, IDENTITIES, Service


class Handler(BaseHTTPRequestHandler):
    server_version = "AgentTeachingLab"

    def log_message(self, *args):
        pass  # Avoid logging demo request content or tokens.

    def respond(self, status: int, data: dict):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def identity(self):
        identity = IDENTITIES.get(self.headers.get("X-Demo-Token", ""))
        if not identity:
            raise PermissionError("demo identity required")
        return identity

    def handle_request(self):
        identity = self.identity()
        service = self.server.service
        if self.command == "GET" and self.path == "/api/capabilities":
            return {"model_enabled": self.server.provider_factory is not None}
        if self.command == "GET" and self.path.startswith("/api/drafts/"):
            return service.get_draft(identity, self.path.rsplit("/", 1)[-1])
        if self.command == "GET" and self.path.startswith("/api/documents/"):
            return service.get_document(identity, self.path.rsplit("/", 1)[-1])
        if self.command != "POST":
            raise LookupError("route not found")
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 4096:
            raise ValueError("body must be 1–4096 bytes")
        data = json.loads(self.rfile.read(length))
        if not isinstance(data, dict):
            raise ValueError("JSON object required")
        if self.path == "/api/ask":
            return service.ask(identity, data.get("question"))
        if self.path == "/api/model-ask":
            if self.server.provider_factory is None:
                raise LookupError("model mode is disabled")
            question = data.get("question")
            if not isinstance(question, str) or not question.strip() or len(question) > 500 or set(data) != {"question"}:
                raise ValueError("question must be 1–500 characters")
            try:
                return run_agent(service, identity, question, self.server.provider_factory())
            except Exception:
                # Provider errors can include request data; never return them to the client.
                raise ModelUnavailable from None
        if self.path == "/api/document-update":
            return service.change_document(identity, data.get("document_id"), data.get("expected_revision"), data.get("text"))
        if self.path == "/api/document-withdraw":
            return service.change_document(identity, data.get("document_id"), data.get("expected_revision"), withdraw=True)
        if self.path == "/api/drafts":
            return service.create_draft(identity, data.get("text"))
        if self.path == "/api/draft-update":
            return service.update_draft(identity, data.get("draft_id"), data.get("expected_version"), data.get("text"))
        if self.path == "/api/approve":
            return service.approve(identity, data.get("draft_id"), data.get("reviewed_version"))
        if self.path == "/api/revoke":
            return service.revoke(identity, data.get("draft_id"))
        if self.path == "/api/submit":
            return service.submit(identity, data.get("draft_id"), data.get("operation_id"))
        raise LookupError("route not found")

    def dispatch(self):
        static_files = {"/": ("index.html", "text/html; charset=utf-8"),
                        "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                        "/style.css": ("style.css", "text/css; charset=utf-8")}
        if self.command == "GET" and self.path in static_files:
            filename, content_type = static_files[self.path]
            body = (Path(__file__).resolve().parent / filename).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        try:
            self.respond(200, self.handle_request())
        except PermissionError:
            self.respond(403, {"error": "forbidden"})
        except LookupError:
            self.respond(404, {"error": "not found"})
        except ConflictError:
            self.respond(409, {"error": "resource changed; review again"})
        except (ValueError, TypeError, json.JSONDecodeError):
            self.respond(400, {"error": "invalid request"})
        except ModelUnavailable:
            self.respond(502, {"error": "model request failed"})

    do_GET = dispatch
    do_POST = dispatch


class ModelUnavailable(Exception):
    pass


def make_server(path: str, port: int = 8765, *, provider_factory=None, **service_options):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.service = Service(path, **service_options)
    server.provider_factory = provider_factory
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Local teaching server; fictional data only")
    parser.add_argument("--enable-model", action="store_true", help="allow paid external model requests from /api/model-ask")
    args = parser.parse_args()
    provider_factory = None
    if args.enable_model:
        model = os.environ.get("OPENAI_MODEL")
        if not model or not os.environ.get("OPENAI_API_KEY") or not importlib.util.find_spec('openai'):
            parser.error("--enable-model 需要 openai SDK、OPENAI_MODEL 和 OPENAI_API_KEY")
        provider_factory = lambda: OpenAIResponsesProvider(model)
    db_path = Path(__file__).resolve().parent / "lab.sqlite3"
    print("教学服务仅监听 http://127.0.0.1:8765；不要用于真实数据。", flush=True)
    if provider_factory:
        print("模型接口已启用：问题和命中的本地演示文档可能发送到外部服务并产生费用。", flush=True)
    server = make_server(str(db_path), provider_factory=provider_factory)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n教学服务已停止。")
    finally:
        server.server_close()
