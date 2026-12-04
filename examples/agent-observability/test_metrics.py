import unittest
from metrics import coverage, streaming_metrics


class MetricsTests(unittest.TestCase):
    def test_overlapping_spans_count_wall_time_once(self):
        self.assertEqual(coverage(0, 1000, [(100, 700), (400, 900)]),
                         {'covered_ms': 800, 'unattributed_ms': 200})

    def test_nested_touching_and_empty_spans(self):
        self.assertEqual(coverage(0, 100, [(10, 80), (20, 30), (80, 90)])['covered_ms'], 80)
        self.assertEqual(coverage(0, 100, [])['unattributed_ms'], 100)

    def test_invalid_intervals_do_not_silently_produce_attribution(self):
        for spans in [[(-1, 4)], [(4, 4)], [(5, 4)], [(0, 101)], [(float('nan'), 4)]]:
            with self.subTest(spans=spans), self.assertRaises(ValueError):
                coverage(0, 100, spans)

    def test_unknown_is_not_zero(self):
        self.assertEqual(streaming_metrics(0, 1000, None, 40),
                         {'ttfc_ms': None, 'approx_output_tokens_per_second': None})
        self.assertIsNone(streaming_metrics(0, 1000, 200, None)['approx_output_tokens_per_second'])
        self.assertIsNone(streaming_metrics(0, 1000, 1000, 1)['approx_output_tokens_per_second'])

    def test_known_values_and_invalid_count(self):
        self.assertEqual(streaming_metrics(0, 1000, 200, 40),
                         {'ttfc_ms': 200, 'approx_output_tokens_per_second': 50.0})
        with self.assertRaises(ValueError):
            streaming_metrics(0, 1000, 200, -1)


if __name__ == '__main__':
    unittest.main()
