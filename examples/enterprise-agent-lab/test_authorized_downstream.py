from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from authorized_downstream import AuthorizedDownstream, sign_intent


class AuthorizedDownstreamTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = str(Path(self.tmp.name) / 'downstream.sqlite3')
        self.key = b'demo-key-never-use-in-production'
        self.now = 1000
        self.service = AuthorizedDownstream(self.path, self.key, clock=lambda: self.now)
        self.signature = sign_intent(self.key, 'support', 'op-1', 'refund', 1300)

    def count(self):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute('SELECT count(*) FROM tickets').fetchone()[0]

    def test_late_first_write_is_rejected_without_side_effect(self):
        self.now = 1300
        with self.assertRaises(PermissionError):
            self.service.create('support', 'op-1', 'refund', 1300, self.signature)
        self.assertEqual(self.count(), 0)

    def test_replay_after_expiry_returns_receipt_without_new_write(self):
        self.assertFalse(self.service.create('support', 'op-1', 'refund', 1300, self.signature)['replayed'])
        self.now = 1300
        self.assertTrue(self.service.create('support', 'op-1', 'refund', 1300, self.signature)['replayed'])
        self.assertEqual(self.count(), 1)

    def test_tampering_with_signed_fields_is_rejected(self):
        for tenant, op, text, expiry in [('other', 'op-1', 'refund', 1300), ('support', 'op-2', 'refund', 1300),
                                          ('support', 'op-1', 'changed', 1300), ('support', 'op-1', 'refund', 1400)]:
            with self.subTest(tenant=tenant, operation=op, text=text, expiry=expiry):
                with self.assertRaises(PermissionError):
                    self.service.create(tenant, op, text, expiry, self.signature)
        self.assertEqual(self.count(), 0)

    def test_valid_signature_cannot_reuse_id_for_different_intent(self):
        self.service.create('support', 'op-1', 'refund', 1300, self.signature)
        changed = sign_intent(self.key, 'support', 'op-1', 'changed', 1300)
        with self.assertRaises(ValueError):
            self.service.create('support', 'op-1', 'changed', 1300, changed)
        self.assertEqual(self.count(), 1)

    def test_malformed_signature_is_rejected(self):
        for signature in (None, '', '签名', 'f' * 64):
            with self.subTest(signature=signature):
                with self.assertRaises(PermissionError):
                    self.service.create('support', 'op-1', 'refund', 1300, signature)
        self.assertEqual(self.count(), 0)

    def test_concurrent_first_attempts_create_once(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: self.service.create('support', 'op-1', 'refund', 1300, self.signature), range(4)))
        self.assertEqual(sum(not result['replayed'] for result in results), 1)
        self.assertEqual(self.count(), 1)


if __name__ == '__main__':
    unittest.main()
