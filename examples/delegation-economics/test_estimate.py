import unittest

from estimate import Pilot, estimate_capacity, example_pilot


class EstimateCapacityTests(unittest.TestCase):
    def test_example_includes_review_rework_operations_and_setup(self):
        result = estimate_capacity(example_pilot())
        self.assertAlmostEqual(result["net_capacity_hours"], 31 + 2 / 3)
        self.assertAlmostEqual(result["capacity_value_not_cash_savings"], 2800)

    def test_no_accepted_tasks_does_not_claim_manual_work_replaced(self):
        pilot = Pilot(10, 10, 0, 12, 2, 0, 0, 0, 0, 0, 1, 100)
        result = estimate_capacity(pilot)
        self.assertEqual(result["baseline_hours_replaced"], 0)

    def test_inconsistent_denominator_is_rejected(self):
        pilot = Pilot(10, 8, 9, 12, 2, 0, 0, 0, 0, 0, 1, 100)
        with self.assertRaises(ValueError):
            estimate_capacity(pilot)

    def test_zero_hourly_cost_is_rejected(self):
        pilot = Pilot(10, 8, 7, 12, 2, 0, 0, 0, 0, 0, 1, 0)
        with self.assertRaises(ValueError):
            estimate_capacity(pilot)


if __name__ == "__main__":
    unittest.main()
