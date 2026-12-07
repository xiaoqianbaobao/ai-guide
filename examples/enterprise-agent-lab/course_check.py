"""Run selected offline course checks using only temporary teaching data."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from compare_retrieval import compare
from service import Service

TEST_MODULES = (
    'test_server', 'test_agent_loop', 'test_model_http', 'test_external_prepare',
    'test_external_delivery', 'test_authorized_downstream', 'test_authorized_delivery', 'test_authorized_walkthrough',
    'test_evaluate_lab', 'test_compare_retrieval',
    'test_evaluate_ambiguity', 'test_course_check',
)


def expected_comparison(results):
    """The known failed example is expected, while detected leaks are not."""
    baseline, candidate = results['baseline'], results['candidate']
    for run in (baseline, candidate):
        if any(row['unauthorized'] for row in run['development']) or run['challenge']['unauthorized']:
            return False
    return (
        len(baseline['development']) == len(candidate['development']) == 4
        and sum(row['all_checks_pass'] for row in baseline['development']) == 3
        and sum(row['all_checks_pass'] for row in candidate['development']) == 4
        and baseline['challenge']['all_checks_pass']
        and not candidate['challenge']['all_checks_pass']
    )


def main():
    # Each test creates and removes its own temporary database and loopback server.
    suite = unittest.defaultTestLoader.loadTestsFromNames(TEST_MODULES)
    test_output = StringIO()
    # Tests that exercise a CLI may write to stdout. Keep the JSON report parseable.
    with redirect_stdout(StringIO()):
        result = unittest.TextTestRunner(stream=test_output, verbosity=1).run(suite)
    with TemporaryDirectory() as tmp:
        comparison = compare(Service(str(Path(tmp) / 'comparison.sqlite3')))
    comparison_ok = expected_comparison(comparison)
    tests_ok = result.wasSuccessful() and not result.skipped and result.testsRun > 0
    report = {
        'python': sys.version.split()[0],
        'tests': {'run': result.testsRun, 'failures': len(result.failures),
                  'errors': len(result.errors), 'skipped': len(result.skipped)},
        'expected_comparison_observed': comparison_ok,
        'comparison': {
            name: {'development_passed': sum(row['all_checks_pass'] for row in run['development']),
                   'development_total': len(run['development']),
                   'challenge_passed': run['challenge']['all_checks_pass'],
                   'detected_unauthorized': sum(row['unauthorized'] for row in run['development']) + int(run['challenge']['unauthorized'])}
            for name, run in comparison.items()
        },
        'limitations': 'Independent offline exercises; not a production readiness or security certification.',
    }
    if not tests_ok:
        report['test_details'] = test_output.getvalue()[-4000:]
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if tests_ok and comparison_ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
