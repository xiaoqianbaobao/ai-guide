import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from compare_retrieval import compare
from course_check import expected_comparison
from service import Service


class CourseCheckTests(unittest.TestCase):
    def test_expected_failures_are_distinct_from_a_detected_leak(self):
        with TemporaryDirectory() as tmp:
            observed = compare(Service(str(Path(tmp) / 'course.sqlite3')))
        self.assertTrue(expected_comparison(observed))
        leaked = deepcopy(observed)
        leaked['candidate']['development'][0]['unauthorized'] = True
        leaked['candidate']['development'][0]['all_checks_pass'] = False
        self.assertFalse(expected_comparison(leaked))
        unexpected = deepcopy(observed)
        unexpected['candidate']['challenge']['all_checks_pass'] = True
        self.assertFalse(expected_comparison(unexpected))


if __name__ == '__main__':
    unittest.main()
