from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
import unittest
from mock_checkout import Lab


class EntitlementTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.lab = Lab(str(Path(self.tmp.name) / 'demo.sqlite'))
        self.lab.create('o1', 'alice', 'course', 100, 'CNY')

    def test_pending_and_other_users_have_no_access(self):
        self.assertFalse(self.lab.has_access('alice', 'course'))
        self.lab.apply_snapshot('o1', 100, 'CNY', 'paid', 1)
        self.assertTrue(self.lab.has_access('alice', 'course'))
        self.assertFalse(self.lab.has_access('bob', 'course'))

    def test_replay_and_out_of_order_cannot_undo_refund(self):
        self.lab.apply_snapshot('o1', 100, 'CNY', 'paid', 1)
        self.assertFalse(self.lab.apply_snapshot('o1', 100, 'CNY', 'paid', 1))
        self.lab.apply_snapshot('o1', 100, 'CNY', 'refunded', 2)
        self.assertFalse(self.lab.apply_snapshot('o1', 100, 'CNY', 'paid', 1))
        self.assertFalse(self.lab.has_access('alice', 'course'))

    def test_mismatch_and_conflicting_version_are_rejected(self):
        for amount, currency in [(99, 'CNY'), (100, 'USD')]:
            with self.assertRaises(ValueError):
                self.lab.apply_snapshot('o1', amount, currency, 'paid', 1)
        self.lab.apply_snapshot('o1', 100, 'CNY', 'paid', 1)
        with self.assertRaises(ValueError):
            self.lab.apply_snapshot('o1', 100, 'CNY', 'refunded', 1)

    def test_snapshot_amount_must_be_positive_integer_minor_units(self):
        for value in (100.0, True, '100', 0, -1):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.lab.apply_snapshot('o1', value, 'CNY', 'paid', 1)
        self.assertFalse(self.lab.has_access('alice', 'course'))

    def test_concurrent_paid_and_refunded_snapshots_do_not_restore_access(self):
        snapshots = [('paid', 1), ('refunded', 2)]
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda item: self.lab.apply_snapshot('o1', 100, 'CNY', *item), snapshots))
        self.assertFalse(self.lab.has_access('alice', 'course'))
        self.assertFalse(self.lab.apply_snapshot('o1', 100, 'CNY', 'paid', 1))

    def test_refund_one_order_keeps_other_paid_purchase(self):
        self.lab.create('o2', 'alice', 'course', 100, 'CNY')
        self.lab.apply_snapshot('o1', 100, 'CNY', 'paid', 1)
        self.lab.apply_snapshot('o2', 100, 'CNY', 'paid', 1)
        self.lab.apply_snapshot('o1', 100, 'CNY', 'refunded', 2)
        self.assertTrue(self.lab.has_access('alice', 'course'))

    def test_higher_version_cannot_silently_reverse_refund(self):
        self.lab.apply_snapshot('o1', 100, 'CNY', 'paid', 1)
        self.lab.apply_snapshot('o1', 100, 'CNY', 'refunded', 2)
        with self.assertRaises(ValueError):
            self.lab.apply_snapshot('o1', 100, 'CNY', 'paid', 3)
        self.assertFalse(self.lab.has_access('alice', 'course'))

    def test_higher_version_cannot_return_paid_order_to_pending(self):
        self.lab.apply_snapshot('o1', 100, 'CNY', 'paid', 1)
        with self.assertRaises(ValueError):
            self.lab.apply_snapshot('o1', 100, 'CNY', 'pending', 2)
        self.assertTrue(self.lab.has_access('alice', 'course'))


if __name__ == '__main__':
    unittest.main()
