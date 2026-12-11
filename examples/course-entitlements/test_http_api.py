from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import hashlib
import hmac
import json
import unittest

from server import COURSE_ID, create_server


class HttpEntitlementTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        lesson = root / 'private.md'
        lesson.write_text('# private lesson\n', encoding='utf-8')
        self.secret = b'test-only-local-secret-at-least-32-bytes'
        self.server = create_server(root / 'demo.sqlite', self.secret, lesson)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)
        self.base = 'http://127.0.0.1:%s' % self.server.server_address[1]

    def stop_server(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.thread.join(timeout=2)

    def request(self, method, path, payload=None, headers=None):
        data = None if payload is None else json.dumps(payload, separators=(',', ':')).encode('utf-8')
        request = Request(self.base + path, data=data, headers=headers or {}, method=method)
        try:
            with urlopen(request, timeout=2) as response:
                return response.status, response.headers, response.read()
        except HTTPError as response:
            return response.code, response.headers, response.read()

    def order(self, user='alice'):
        status, _, raw = self.request(
            'POST', '/api/orders', {'course_id': COURSE_ID},
            {'Content-Type': 'application/json', 'X-Demo-User': user},
        )
        self.assertEqual(status, 201)
        return json.loads(raw)['order_id']

    def send_event(self, order, state='paid', version=1, event_id='event-1', amount=100, signature_override=None):
        payload = {
            'event_id': event_id,
            'order_id': order,
            'amount_minor': amount,
            'currency': 'CNY',
            'state': state,
            'version': version,
        }
        raw = json.dumps(payload, separators=(',', ':')).encode('utf-8')
        signature = hmac.new(self.secret, raw, hashlib.sha256).hexdigest()
        headers = {
            'Content-Type': 'application/json',
            'X-Demo-Signature': signature_override if signature_override is not None else signature,
        }
        return self.request('POST', '/api/demo/payment-events', payload, headers)

    def test_public_preview_and_server_gated_lesson(self):
        self.assertEqual(self.request('GET', '/api/courses/preview')[0], 200)
        status, _, _ = self.request('GET', '/api/courses/' + COURSE_ID)
        self.assertEqual(status, 401)
        status, headers, _ = self.request('GET', '/api/courses/' + COURSE_ID, headers={'X-Demo-User': 'alice'})
        self.assertEqual(status, 403)
        self.assertEqual(headers.get('Cache-Control'), 'no-store, private')

    def test_paid_event_grants_only_the_order_owner_access(self):
        order = self.order('alice')
        status, _, raw = self.send_event(order)
        self.assertEqual(status, 202)
        self.assertTrue(json.loads(raw)['state_changed'])
        status, _, body = self.request('GET', '/api/courses/' + COURSE_ID, headers={'X-Demo-User': 'alice'})
        self.assertEqual(status, 200)
        self.assertIn(b'private lesson', body)
        status, _, _ = self.request('GET', '/api/courses/' + COURSE_ID, headers={'X-Demo-User': 'bob'})
        self.assertEqual(status, 403)

    def test_invalid_signature_and_amount_mismatch_do_not_grant_access(self):
        order = self.order()
        self.assertEqual(self.send_event(order, signature_override='00')[0], 401)
        self.assertEqual(self.send_event(order, amount=99)[0], 409)
        status, _, _ = self.request('GET', '/api/courses/' + COURSE_ID, headers={'X-Demo-User': 'alice'})
        self.assertEqual(status, 403)

    def test_duplicate_event_is_idempotent_and_refund_revokes_access(self):
        order = self.order()
        self.assertEqual(self.send_event(order)[0], 202)
        status, _, raw = self.send_event(order)
        self.assertEqual(status, 202)
        self.assertFalse(json.loads(raw)['state_changed'])
        self.assertEqual(self.request('GET', '/api/courses/' + COURSE_ID, headers={'X-Demo-User': 'alice'})[0], 200)
        self.assertEqual(self.send_event(order, state='refunded', version=2, event_id='event-2')[0], 202)
        self.assertEqual(self.request('GET', '/api/courses/' + COURSE_ID, headers={'X-Demo-User': 'alice'})[0], 403)

    def test_order_price_is_server_owned_and_user_header_is_demo_only(self):
        status, _, _ = self.request(
            'POST', '/api/orders', {'course_id': COURSE_ID, 'amount_minor': 1},
            {'Content-Type': 'application/json', 'X-Demo-User': 'alice'},
        )
        self.assertEqual(status, 400)
        status, _, _ = self.request(
            'POST', '/api/orders', {'course_id': COURSE_ID},
            {'Content-Type': 'application/json', 'X-Demo-User': 'alice<script>'},
        )
        self.assertEqual(status, 401)

    def test_conflicting_reuse_of_an_event_id_is_rejected(self):
        order = self.order()
        self.assertEqual(self.send_event(order, event_id='same-id')[0], 202)
        status, _, _ = self.send_event(order, state='refunded', version=2, event_id='same-id')
        self.assertEqual(status, 409)
        self.assertEqual(self.request('GET', '/api/courses/' + COURSE_ID, headers={'X-Demo-User': 'alice'})[0], 200)


if __name__ == '__main__':
    unittest.main()
