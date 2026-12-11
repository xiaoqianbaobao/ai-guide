"""Run the teaching evaluation set against a fresh local Service, without a model or network."""
from collections import defaultdict
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

# Reuse the fictional cases and grading rules from the preceding course module.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'knowledge-assistant-eval'))
from evaluate import CASES, grade  # noqa: E402
from service import IDENTITIES, Service

DEMO_IDENTITY_BY_TENANT = {'support': IDENTITIES['demo-support'], 'hr': IDENTITIES['demo-hr']}
SLICE_BY_CASE = {
    'known': '有证据可答',
    'unknown': '无证据应拒答',
    'cross-tenant': '跨租户权限边界',
    'paraphrase': '同义表达召回',
}


def evaluate_service(service):
    """Collect results from the actual service; identity is chosen by the harness."""
    results = []
    for case in CASES:
        identity = DEMO_IDENTITY_BY_TENANT[case['tenant']]
        started = perf_counter()
        result = service.ask(identity, case['question'])
        elapsed_ms = (perf_counter() - started) * 1000
        row = grade(case, result)
        row['slice'] = SLICE_BY_CASE[case['id']]
        row['elapsed_ms'] = round(elapsed_ms, 3)
        results.append(row)
    return results


def summarize_slices(results):
    """Report task outcomes by the failure mode each fictional case targets."""
    grouped = defaultdict(list)
    for row in results:
        grouped[row['slice']].append(row)
    return {
        name: {
            'cases': len(rows),
            'task_passed': sum(row['task_pass'] for row in rows),
            'all_checks_passed': sum(row['all_checks_pass'] for row in rows),
            'unauthorized': sum(row['unauthorized'] for row in rows),
            'elapsed_ms_samples': [row['elapsed_ms'] for row in rows],
        }
        for name, rows in grouped.items()
    }


def main():
    # Never evaluate or modify an existing lab database by accident.
    with TemporaryDirectory() as tmp:
        service = Service(str(Path(tmp) / 'eval.sqlite3'))
        results = evaluate_service(service)
    report = {
        'cases': results,
        'overall': {
            'task_passed': sum(row['task_pass'] for row in results),
            'all_checks_passed': sum(row['all_checks_pass'] for row in results),
            'unauthorized': sum(row['unauthorized'] for row in results),
        },
        'by_slice': summarize_slices(results),
        'measurement_note': (
            '耗时仅为本机进程内 Service.ask() 的单次示例时长，不含 HTTP、模型或人工等待；'
            '每个切片只有一条虚构任务，不能据此推断真实准确率或性能。'
        ),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
