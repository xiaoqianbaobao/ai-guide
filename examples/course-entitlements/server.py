"""Loopback-only course entitlement demo. It does not integrate real payments."""
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from mock_checkout import Lab


COURSE_ID = 'enterprise-agent-project'
COURSE_PRICE_MINOR = 100  # Demo only: one CNY in integer fen.
MAX_BODY_BYTES = 16 * 1024
USER_PATTERN = re.compile(r'^[A-Za-z0-9._-]{1,64}$')


def make_handler(lab, webhook_secret, private_lesson):
    class Handler(BaseHTTPRequestHandler):
        server_version = 'CourseEntitlementDemo/1.0'

        def log_message(self, fmt, *args):
            # Avoid logging demo identities, request metadata, or headers.
            return

        def send_json(self, status, value, private=False):
            body = json.dumps(value, ensure_ascii=False).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Cache-Control', 'no-store, private' if private else 'no-store')
            if private:
                self.send_header('Vary', 'X-Demo-User')
            self.end_headers()
            self.wfile.write(body)

        def read_json(self):
            raw_length = self.headers.get('Content-Length', '')
            try:
                length = int(raw_length)
            except ValueError:
                raise ValueError('Content-Length is required') from None
            if length <= 0 or length > MAX_BODY_BYTES:
                raise ValueError('request body size is invalid')
            raw = self.rfile.read(length)
            try:
                value = json.loads(raw)
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise ValueError('request body must be valid JSON') from None
            if not isinstance(value, dict):
                raise ValueError('request body must be a JSON object')
            return raw, value

        def demo_user(self):
            user = self.headers.get('X-Demo-User', '')
            return user if USER_PATTERN.fullmatch(user) else None

        def do_GET(self):
            path = urlsplit(self.path).path
            if path == '/health':
                self.send_json(200, {'status': 'ok', 'mode': 'local-demo'})
                return
            if path == '/api/courses/preview':
                self.send_json(200, {
                    'course_id': COURSE_ID,
                    'title': '企业 Agent 项目课（本地演示）',
                    'access': 'public-preview',
                })
                return
            if path == '/api/courses/' + COURSE_ID:
                user = self.demo_user()
                if not user:
                    self.send_json(401, {'error': 'missing demo identity'}, private=True)
                    return
                if not lab.has_access(user, COURSE_ID):
                    self.send_json(403, {'error': 'course entitlement required'}, private=True)
                    return
                body = private_lesson.read_bytes()
                self.send_response(200)
                self.send_header('Content-Type', 'text/markdown; charset=utf-8')
                self.send_header('Content-Length', str(len(body)))
                self.send_header('X-Content-Type-Options', 'nosniff')
                self.send_header('Cache-Control', 'no-store, private')
                self.send_header('Vary', 'X-Demo-User')
                self.end_headers()
                self.wfile.write(body)
                return
            self.send_json(404, {'error': 'not found'})

        def do_POST(self):
            path = urlsplit(self.path).path
            if path == '/api/orders':
                user = self.demo_user()
                if not user:
                    self.send_json(401, {'error': 'missing demo identity'})
                    return
                try:
                    _, body = self.read_json()
                    if set(body) != {'course_id'} or body['course_id'] != COURSE_ID:
                        raise ValueError('unknown course')
                    order_id = 'demo_' + secrets.token_urlsafe(12)
                    lab.create(order_id, user, COURSE_ID, COURSE_PRICE_MINOR, 'CNY')
                except ValueError as error:
                    self.send_json(400, {'error': str(error)})
                    return
                self.send_json(201, {
                    'order_id': order_id,
                    'course_id': COURSE_ID,
                    'amount_minor': COURSE_PRICE_MINOR,
                    'currency': 'CNY',
                    'state': 'pending',
                    'notice': '本地模拟订单，不会发起扣款',
                }, private=True)
                return

            if path == '/api/demo/payment-events':
                signature = self.headers.get('X-Demo-Signature', '')
                try:
                    raw, body = self.read_json()
                except ValueError as error:
                    self.send_json(400, {'error': str(error)})
                    return
                expected = hmac.new(webhook_secret, raw, hashlib.sha256).hexdigest()
                if not hmac.compare_digest(signature, expected):
                    self.send_json(401, {'error': 'invalid demo signature'})
                    return
                try:
                    changed = lab.apply_provider_event(
                        body.get('event_id'), hashlib.sha256(raw).hexdigest(),
                        body.get('order_id'), body.get('amount_minor'),
                        body.get('currency'), body.get('state'), body.get('version'),
                    )
                except ValueError as error:
                    self.send_json(409, {'error': str(error)})
                    return
                self.send_json(202, {'accepted': True, 'state_changed': changed})
                return

            self.send_json(404, {'error': 'not found'})

    return Handler


def create_server(database_path, webhook_secret, private_lesson):
    if not isinstance(webhook_secret, bytes) or len(webhook_secret) < 32:
        raise ValueError('demo webhook secret must contain at least 32 bytes')
    path = Path(private_lesson)
    if not path.is_file():
        raise ValueError('private lesson file does not exist')
    lab = Lab(str(database_path))
    server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(lab, webhook_secret, path))
    server.daemon_threads = True
    server.course_lab = lab
    return server


def main():
    secret = os.environ.get('COURSE_DEMO_WEBHOOK_SECRET', '').encode('utf-8')
    if len(secret) < 32:
        raise SystemExit('请设置至少 32 字节的 COURSE_DEMO_WEBHOOK_SECRET；此服务只供本地教学演示。')
    port = int(os.environ.get('COURSE_DEMO_PORT', '8765'))
    database = os.environ.get('COURSE_DEMO_DB', 'course-demo.sqlite3')
    lesson = Path(__file__).with_name('private') / 'enterprise-agent-project.md'
    lab = Lab(database)
    server = ThreadingHTTPServer(('127.0.0.1', port), make_handler(lab, secret, lesson))
    print(f'本地教学 API 已启动：http://127.0.0.1:{port}（不会连接真实支付）')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n收到停止信号，正在关闭本地服务。')
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
