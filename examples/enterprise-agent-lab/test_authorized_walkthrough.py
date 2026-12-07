import unittest

from authorized_walkthrough import run_scenario


class WalkthroughTests(unittest.TestCase):
    def test_three_distinct_outcomes(self):
        for name, sent, exists, reconciled in (
            ('normal', 'confirmed', True, 'confirmed'),
            ('expired', 'unknown', False, 'unknown'),
            ('lost_response', 'unknown', True, 'confirmed'),
        ):
            with self.subTest(scenario=name):
                self.assertEqual(run_scenario(name), {
                    'scenario': name, 'after_send': sent,
                    'downstream_record_exists': exists, 'after_reconcile': reconciled,
                })

    def test_unknown_scenario_is_rejected(self):
        with self.assertRaises(ValueError):
            run_scenario('other')
