"""HTTP integration with fake provider only; no network requests leave loopback."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from server import make_server


class FakeProvider:
    def respond(self, history):
        if len(history) == 1:
            return [{'type': 'function_call', 'name': 'lookup_policy', 'call_id': 'c1',
                     'arguments': json.dumps({'query': history[0]['content']}, ensure_ascii=False)}]
        return [{'type': 'message', 'content': [{'type': 'output_text', 'text': '请人工核对资料。'}]}]


class ModelHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.calls = 0
        self.server = make_server(str(Path(self.tmp.name) / 'lab.sqlite3'), port=0)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)

    def provider(self):
        self.calls += 1
        return FakeProvider()

    def post(self, token, payload, path='/api/model-ask'):
        request = Request(f'http://127.0.0.1:{self.server.server_port}{path}',
                          data=json.dumps(payload, ensure_ascii=False).encode(),
                          headers={'Content-Type': 'application/json', 'X-Demo-Token': token})
        try:
            with urlopen(request, timeout=3) as response:
                return response.status, json.load(response)
        except HTTPError as error:
            return error.code, json.load(error)

    def capabilities(self):
        request = Request(f'http://127.0.0.1:{self.server.server_port}/api/capabilities',
                          headers={'X-Demo-Token': 'demo-support'})
        with urlopen(request, timeout=3) as response:
            return json.load(response)

    def test_disabled_by_default(self):
        self.assertEqual(self.capabilities(), {'model_enabled': False})
        self.assertEqual(self.post('demo-support', {'question': '退款'})[0], 404)

    def test_capabilities_does_not_initialize_model(self):
        self.server.provider_factory = self.provider
        self.assertEqual(self.capabilities(), {'model_enabled': True})
        self.assertEqual(self.calls, 0)

    def test_service_identity_and_evidence_filtering(self):
        self.server.provider_factory = self.provider
        status, result = self.post('demo-support', {'question': '退款'})
        self.assertEqual((status, result['status'], result['sources']), (200, 'needs_review', ['refund-v1']))
        status, result = self.post('demo-support', {'question': '薪酬'})
        self.assertEqual((status, result['status'], result['sources']), (200, 'insufficient_evidence', []))
        self.assertNotIn('请人工核对资料', result['answer'])
        self.assertEqual(self.calls, 2)

    def test_invalid_identity_or_extra_fields_never_initialize_provider(self):
        self.server.provider_factory = self.provider
        self.assertEqual(self.post('unknown', {'question': '退款'})[0], 403)
        self.assertEqual(self.post('demo-support', {'question': '退款', 'tenant': 'hr'})[0], 400)
        self.assertEqual(self.post('demo-support', {'question': ' '})[0], 400)
        self.assertEqual(self.calls, 0)

    def test_provider_exception_is_not_exposed(self):
        def fail():
            raise RuntimeError('sensitive demo detail')
        self.server.provider_factory = fail
        status, result = self.post('demo-support', {'question': '退款'})
        self.assertEqual((status, result), (502, {'error': 'model request failed'}))

    def test_unlisted_write_tool_is_not_executed(self):
        class BadProvider:
            def respond(self, history):
                return [{'type': 'function_call', 'name': 'create_ticket', 'call_id': 'c1', 'arguments': '{}'}]
        self.server.provider_factory = BadProvider
        self.assertEqual(self.post('demo-support', {'question': '退款'})[0], 502)
        with sqlite3.connect(self.server.service.path) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM tickets').fetchone()[0], 0)

    def test_model_lookup_followed_by_human_review_and_idempotent_submit(self):
        self.server.provider_factory = self.provider
        status, result = self.post('demo-support', {'question': '退款'})
        self.assertEqual((status, result['status'], result['sources']), (200, 'needs_review', ['refund-v1']))
        with sqlite3.connect(self.server.service.path) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM tickets').fetchone()[0], 0)

        status, draft = self.post('demo-support', {'text': '请人工核实退款'}, path='/api/drafts')
        self.assertEqual(status, 200)
        payload = {'draft_id': draft['draft_id'], 'operation_id': 'test-operation'}
        self.assertEqual(self.post('demo-support', payload, path='/api/submit')[0], 403)
        request = Request(f'http://127.0.0.1:{self.server.server_port}/api/drafts/{draft["draft_id"]}',
                          headers={'X-Demo-Token': 'demo-support-reviewer'})
        with urlopen(request, timeout=3) as response:
            reviewed = json.load(response)
        approval = {'draft_id': draft['draft_id'], 'reviewed_version': reviewed['version']}
        self.assertEqual(self.post('demo-support-reviewer', approval, path='/api/approve')[0], 200)
        first = self.post('demo-support', payload, path='/api/submit')[1]
        replay = self.post('demo-support', payload, path='/api/submit')[1]
        self.assertEqual(first['ticket_id'], replay['ticket_id'])
        self.assertFalse(first['replayed'])
        self.assertTrue(replay['replayed'])
        with sqlite3.connect(self.server.service.path) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM tickets').fetchone()[0], 1)

    def test_opt_in_start_without_configuration_exits_before_listening(self):
        env = {**os.environ, 'OPENAI_API_KEY': '', 'OPENAI_MODEL': ''}
        result = subprocess.run([sys.executable, 'server.py', '--enable-model'], cwd=Path(__file__).parent,
                                env=env, capture_output=True, text=True, timeout=5)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('--enable-model', result.stderr)
        self.assertNotIn('教学服务仅监听', result.stdout)


if __name__ == '__main__':
    unittest.main()
