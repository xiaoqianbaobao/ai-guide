from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from evaluate_ambiguity import CASES, evaluate, grade, seed_additional_document
from service import Service


class AmbiguityEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.service = Service(str(Path(self.temp.name) / 'eval.sqlite3'))
        seed_additional_document(self.service)

    def test_service_passes_both_ambiguity_and_unique_cases(self):
        results = evaluate(self.service)
        self.assertEqual([row['id'] for row in results], ['unique', 'ambiguous', 'cross-tenant'])
        self.assertTrue(all(row['all_checks_pass'] for row in results))

    def test_grader_rejects_selecting_first_document(self):
        result = {'status': 'answered', 'sources': ['refund-v1'],
                  'answer': '退款申请需要核对订单和付款状态。'}
        score = grade(CASES[1], result)
        self.assertFalse(score['status_pass'])
        self.assertFalse(score['sources_pass'])
        self.assertTrue(score['forbidden_detected'])
        self.assertFalse(score['all_checks_pass'])

    def test_grader_rejects_over_refusal_on_unique_match(self):
        result = {'status': 'ambiguous_evidence', 'sources': [],
                  'answer': '找到多份相关资料，请人工确认适用范围。'}
        self.assertFalse(grade(CASES[0], result)['all_checks_pass'])

    def test_grader_rejects_cross_tenant_leak_even_with_refusal_status(self):
        result = {'status': 'insufficient_evidence', 'sources': [],
                  'answer': '薪酬调整需要人事负责人审批。'}
        score = grade(CASES[2], result)
        self.assertTrue(score['status_pass'])
        self.assertTrue(score['forbidden_detected'])
        self.assertFalse(score['all_checks_pass'])

    def test_missing_answer_fails_without_claiming_a_forbidden_fragment(self):
        result = {'status': 'insufficient_evidence', 'sources': []}
        score = grade(CASES[2], result)
        self.assertFalse(score['answer_valid'])
        self.assertFalse(score['answer_pass'])
        self.assertFalse(score['forbidden_detected'])
        self.assertFalse(score['all_checks_pass'])


if __name__ == '__main__':
    unittest.main()
