import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier

from durable_workflow import DurableTasks, VersionConflict


class DurableWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.database = Path(self.temp.name) / 'test.sqlite3'
        self.tasks = DurableTasks(self.database)
        self.tasks.create('a')

    def test_restart_and_duplicate_event(self):
        self.assertTrue(self.tasks.apply('a', 'e1', 'diagnosis_ready', 0))
        restarted = DurableTasks(self.database)
        self.assertEqual(restarted.read('a'), ('awaiting_review', 1))
        self.assertFalse(restarted.apply('a', 'e1', 'diagnosis_ready', 0))
        self.assertEqual(restarted.read('a'), ('awaiting_review', 1))

    def test_new_process_reads_committed_state_and_deduplicates(self):
        self.tasks.apply('a', 'e1', 'diagnosis_ready', 0)
        script = ("from durable_workflow import DurableTasks; import sys; "
                  "s=DurableTasks(sys.argv[1]); print(s.read('a')); "
                  "print(s.apply('a','e1','diagnosis_ready',0))")
        result = subprocess.run([sys.executable, '-c', script, str(self.database)],
                                cwd=Path(__file__).parent, check=True, capture_output=True, text=True)
        self.assertEqual(result.stdout.splitlines(), ["('awaiting_review', 1)", 'False'])

    def test_reused_id_with_different_kind_fails_even_with_stale_version(self):
        self.tasks.apply('a', 'e1', 'diagnosis_ready', 0)
        with self.assertRaises(ValueError):
            self.tasks.apply('a', 'e1', 'review_approved', 0)
        self.assertEqual(self.tasks.read('a'), ('awaiting_review', 1))

    def test_stale_actor_cannot_advance(self):
        first = self.tasks.read('a')[1]
        second = self.tasks.read('a')[1]
        self.tasks.apply('a', 'e1', 'diagnosis_ready', first)
        with self.assertRaises(VersionConflict):
            self.tasks.apply('a', 'e2', 'review_approved', second)
        self.assertEqual(self.tasks.read('a'), ('awaiting_review', 1))
        self.assertTrue(self.tasks.apply('a', 'e2', 'review_approved', 1))

    def test_competing_workers_only_one_commits(self):
        barrier = Barrier(2)

        def worker(event_id):
            service = DurableTasks(self.database)
            version = service.read('a')[1]
            barrier.wait(timeout=5)
            try:
                return service.apply('a', event_id, 'diagnosis_ready', version)
            except VersionConflict:
                return False

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(worker, ['worker-1', 'worker-2']))
        self.assertEqual(sorted(results), [False, True])
        self.assertEqual(self.tasks.read('a'), ('awaiting_review', 1))
        with closing(self.tasks.connect()) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM events').fetchone()[0], 1)

    def test_transaction_rolls_back_event_if_state_update_fails(self):
        with closing(self.tasks.connect()) as db:
            db.execute("CREATE TRIGGER fail_update BEFORE UPDATE ON tasks BEGIN SELECT RAISE(ABORT, 'injected'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.tasks.apply('a', 'e1', 'diagnosis_ready', 0)
        self.assertEqual(self.tasks.read('a'), ('investigating', 0))
        with closing(self.tasks.connect()) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM events').fetchone()[0], 0)
            db.execute('DROP TRIGGER fail_update')
        self.assertTrue(self.tasks.apply('a', 'e1', 'diagnosis_ready', 0))

    def test_invalid_transition_does_not_consume_event_id(self):
        with self.assertRaises(ValueError):
            self.tasks.apply('a', 'e1', 'review_approved', 0)
        self.assertTrue(self.tasks.apply('a', 'e1', 'diagnosis_ready', 0))

    def test_event_id_scoped_to_task(self):
        self.tasks.create('b')
        self.assertTrue(self.tasks.apply('a', 'same', 'diagnosis_ready', 0))
        self.assertTrue(self.tasks.apply('b', 'same', 'diagnosis_ready', 0))
        self.assertEqual(self.tasks.read('b'), ('awaiting_review', 1))


if __name__ == '__main__':
    unittest.main()
