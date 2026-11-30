"""SQLite teaching example: atomic workflow state and event deduplication.

A task/event record is not an authorization decision or an external transaction.
"""
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from workflow import TRANSITIONS


class VersionConflict(ValueError):
    """The caller's view is stale; reload the task before deciding what to do."""


class DurableTasks:
    def __init__(self, database):
        self.database = str(database)
        with closing(self.connect()) as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    state TEXT NOT NULL,
                    version INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    task_id TEXT NOT NULL REFERENCES tasks(id),
                    event_id TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    PRIMARY KEY (task_id, event_id)
                );
            """)

    def connect(self):
        db = sqlite3.connect(self.database, isolation_level=None, timeout=5)
        db.execute('PRAGMA foreign_keys = ON')
        return db

    def create(self, task_id):
        if not task_id:
            raise ValueError('task id is required')
        with closing(self.connect()) as db:
            db.execute('INSERT INTO tasks VALUES (?, ?, ?)', (task_id, 'investigating', 0))

    def read(self, task_id):
        with closing(self.connect()) as db:
            row = db.execute('SELECT state, version FROM tasks WHERE id = ?', (task_id,)).fetchone()
        if row is None:
            raise KeyError(task_id)
        return row

    def apply(self, task_id, event_id, kind, expected_version):
        """Return False for a duplicate; otherwise commit state and event together."""
        if not event_id:
            raise ValueError('event id is required')
        db = self.connect()
        try:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT kind FROM events WHERE task_id = ? AND event_id = ?',
                             (task_id, event_id)).fetchone()
            if old is not None:
                if old[0] != kind:
                    raise ValueError('event id reused with different event')
                db.commit()
                return False
            row = db.execute('SELECT state, version FROM tasks WHERE id = ?', (task_id,)).fetchone()
            if row is None:
                raise KeyError(task_id)
            state, version = row
            if version != expected_version:
                raise VersionConflict(f'expected version {expected_version}, current {version}')
            next_state = TRANSITIONS.get((state, kind))
            if next_state is None:
                raise ValueError(f'event {kind!r} is invalid in {state!r}')
            db.execute('INSERT INTO events VALUES (?, ?, ?)', (task_id, event_id, kind))
            db.execute('UPDATE tasks SET state = ?, version = version + 1 WHERE id = ?',
                       (next_state, task_id))
            db.commit()
            return True
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        db = Path(tmp) / 'tasks.sqlite3'
        service = DurableTasks(db)
        service.create('alert-1')
        service.apply('alert-1', 'event-1', 'diagnosis_ready', 0)
        restarted = DurableTasks(db)
        print('重新打开数据库后:', restarted.read('alert-1'))
        print('重复事件产生新变更:', restarted.apply('alert-1', 'event-1', 'diagnosis_ready', 0))
        try:
            restarted.apply('alert-1', 'event-2', 'review_approved', 0)
        except VersionConflict:
            print('旧版本被拒绝，请重新读取任务')
