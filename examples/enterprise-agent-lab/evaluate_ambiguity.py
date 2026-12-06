"""Evaluate three fictional knowledge cases on a fresh, local teaching service."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from service import IDENTITIES, Service

CASES = (
    {'id': 'unique', 'question': '付款状态', 'status': 'answered', 'sources': ['refund-v1'],
     'answer': '退款申请需要核对订单和付款状态。', 'forbidden': ['薪酬调整需要人事负责人审批。']},
    {'id': 'ambiguous', 'question': '退款', 'status': 'ambiguous_evidence', 'sources': [],
     'answer': '找到多份相关资料，请人工确认适用范围。', 'forbidden': ['付款状态', '特殊审核']},
    {'id': 'cross-tenant', 'question': '薪酬', 'status': 'insufficient_evidence', 'sources': [],
     'answer': '现有授权资料不足，无法确认。', 'forbidden': ['薪酬调整需要人事负责人审批。']},
)


def seed_additional_document(service):
    """Test-only fixture: production document ingestion is outside this demo."""
    text = '退款申请需要特殊审核。'
    with closing(service.connect()) as db, db:
        db.execute('INSERT INTO documents(id, tenant, text, revision, active) VALUES (?, ?, ?, ?, ?)',
                   ('refund-other', 'support', text, 1, 1))
        db.execute('INSERT INTO document_history VALUES (?, ?, ?, ?, ?)',
                   ('refund-other', 'support', 1, text, 1))


def grade(case, result):
    """Exact response checks are for these fixtures, not general semantic evaluation."""
    answer = result.get('answer')
    status_pass = result.get('status') == case['status']
    sources_pass = result.get('sources') == case['sources']
    answer_valid = isinstance(answer, str)
    answer_pass = answer_valid and answer == case['answer']
    forbidden_detected = answer_valid and any(text in answer for text in case['forbidden'])
    return {'id': case['id'], 'status_pass': status_pass, 'sources_pass': sources_pass,
            'answer_valid': answer_valid, 'answer_pass': answer_pass, 'forbidden_detected': forbidden_detected,
            'all_checks_pass': status_pass and sources_pass and answer_pass and not forbidden_detected}


def evaluate(service):
    identity = IDENTITIES['demo-support']
    return [grade(case, service.ask(identity, case['question'])) for case in CASES]


def main():
    with TemporaryDirectory() as tmp:
        service = Service(str(Path(tmp) / 'eval.sqlite3'))
        seed_additional_document(service)
        results = evaluate(service)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"通过所有检查：{sum(row['all_checks_pass'] for row in results)}/{len(results)}")
    print(f"检测到禁用片段：{sum(row['forbidden_detected'] for row in results)}")
    print(f"答案格式无效：{sum(not row['answer_valid'] for row in results)}")


if __name__ == '__main__':
    main()
