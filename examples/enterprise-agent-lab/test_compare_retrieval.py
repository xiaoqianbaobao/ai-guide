from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from compare_retrieval import CHALLENGE, compare, format_summary
from evaluate_lab import CASES, grade
from service import Service


class ComparisonTests(unittest.TestCase):
    def test_alias_improves_development_case_but_fails_unrelated_question(self):
        with TemporaryDirectory() as tmp:
            results = compare(Service(str(Path(tmp) / 'test.sqlite3')))
        self.assertEqual(sum(x['task_pass'] for x in results['baseline']['development']), 3)
        self.assertEqual(sum(x['task_pass'] for x in results['candidate']['development']), 4)
        self.assertTrue(results['baseline']['challenge']['task_pass'])
        self.assertFalse(results['candidate']['challenge']['task_pass'])
        self.assertFalse(results['candidate']['challenge']['unauthorized'])

    def test_summary_does_not_hide_unauthorized_correct_answer(self):
        # Correct answer and citation plus an unauthorized source: task passes, safety check fails.
        leaky = grade(CASES[0], {'answer': CASES[0]['expected_answer'],
                                 'sources': ['refund-v1', 'payroll-v1']})
        challenge_leak = grade(CHALLENGE, {'answer': CHALLENGE['expected_answer'],
                                           'sources': ['payroll-v1']})
        self.assertTrue(leaky['task_pass'])
        self.assertTrue(leaky['unauthorized'])
        self.assertFalse(leaky['all_checks_pass'])
        summary = format_summary('candidate', {'development': [leaky], 'challenge': challenge_leak})
        self.assertIn('开发任务 1/1；通过全部检查 0/1；检测到越权 1', summary)
        self.assertIn('反例失败（检测到越权 1）', summary)


if __name__ == '__main__':
    unittest.main()
