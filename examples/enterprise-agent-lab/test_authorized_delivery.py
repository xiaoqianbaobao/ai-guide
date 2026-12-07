from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from authorized_delivery import dispatch_authorized, reconcile_authorized
from authorized_downstream import AuthorizedDownstream, sign_intent
from service import ConflictError, IDENTITIES, Service


class AuthorizedDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.now = 1000
        self.key = b'demonstration-key-not-for-production'
        self.service = Service(str(root / 'local.sqlite3'), clock=lambda: self.now)
        self.remote = AuthorizedDownstream(str(root / 'remote.sqlite3'), self.key, clock=lambda: self.now)
        self.operator, self.reviewer = IDENTITIES['demo-support'], IDENTITIES['demo-support-reviewer']
        draft = self.service.create_draft(self.operator, '请核实退款')['draft_id']
        version = self.service.get_draft(self.reviewer, draft)['version']
        self.service.approve(self.reviewer, draft, version)
        self.service.prepare_external_submission(self.operator, draft, 'op-1')

    def count(self):
        with closing(sqlite3.connect(self.remote.path)) as db:
            return db.execute('SELECT count(*) FROM tickets').fetchone()[0]

    def test_normal_and_lost_response_reconciliation(self):
        self.assertEqual(dispatch_authorized(self.service, self.operator, 'op-1', self.remote, self.key, lose_response=True)['state'], 'unknown')
        self.now = 1300  # approval has expired, but a completed write can be reconciled
        self.assertEqual(reconcile_authorized(self.service, self.operator, 'op-1', self.remote), {'state': 'confirmed', 'receipt': 'op-1'})
        self.assertEqual(dispatch_authorized(self.service, self.operator, 'op-1', self.remote, self.key)['state'], 'confirmed')
        self.assertEqual(self.count(), 1)

    def test_expiry_between_claim_and_write_leaves_unknown_without_write(self):
        create = self.remote.create
        def delayed(*args, **kwargs):
            self.now = 1300
            return create(*args, **kwargs)
        with patch.object(self.remote, 'create', side_effect=delayed):
            self.assertEqual(dispatch_authorized(self.service, self.operator, 'op-1', self.remote, self.key)['state'], 'unknown')
        self.assertEqual(self.count(), 0)
        self.assertEqual(reconcile_authorized(self.service, self.operator, 'op-1', self.remote)['state'], 'unknown')

    def test_normal_write_is_confirmed(self):
        self.assertEqual(dispatch_authorized(self.service, self.operator, 'op-1', self.remote, self.key), {'state': 'confirmed', 'receipt': 'op-1'})
        self.assertEqual(self.count(), 1)

    def test_bad_signature_key_cannot_create(self):
        self.assertEqual(dispatch_authorized(self.service, self.operator, 'op-1', self.remote, b'wrong-key')['state'], 'unknown')
        self.assertEqual(self.count(), 0)

    def test_reconcile_rejects_a_different_stored_intent(self):
        self.service.claim_external_submission(self.operator, 'op-1')
        signature = sign_intent(self.key, 'support', 'op-1', 'different', 1300)
        self.remote.create('support', 'op-1', 'different', 1300, signature)
        with self.assertRaises(ConflictError):
            reconcile_authorized(self.service, self.operator, 'op-1', self.remote)
        self.assertEqual(self.service.get_external_submission(self.operator, 'op-1')['state'], 'unknown')

    def test_lookup_timeout_does_not_confirm(self):
        with patch.object(self.remote, 'lookup', side_effect=TimeoutError):
            self.assertEqual(dispatch_authorized(self.service, self.operator, 'op-1', self.remote, self.key)['state'], 'unknown')
        self.assertEqual(self.count(), 1)
        self.assertEqual(reconcile_authorized(self.service, self.operator, 'op-1', self.remote)['state'], 'confirmed')

    def test_concurrent_dispatch_claims_once(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: dispatch_authorized(self.service, self.operator, 'op-1', self.remote, self.key), range(4)))
        self.assertTrue(all(result['state'] in ('unknown', 'confirmed') for result in results))
        self.assertEqual(self.count(), 1)
        self.assertEqual(self.service.get_external_submission(self.operator, 'op-1')['state'], 'confirmed')

    def test_fractional_expiry_can_be_rejected_early_but_not_extended(self):
        self.now = 1000.75
        draft = self.service.create_draft(self.operator, '另一份草稿')['draft_id']
        version = self.service.get_draft(self.reviewer, draft)['version']
        self.service.approve(self.reviewer, draft, version)
        self.service.prepare_external_submission(self.operator, draft, 'op-2')
        self.now = 1300.1  # Before the original 1300.75, but after the rounded deadline 1300.
        self.assertEqual(dispatch_authorized(self.service, self.operator, 'op-2', self.remote, self.key)['state'], 'unknown')
        self.assertEqual(self.count(), 0)


if __name__ == '__main__':
    unittest.main()
