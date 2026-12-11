"""Offline checkout model. No payment API, webhook verification or real users."""
from contextlib import closing
import sqlite3


class Lab:
    def __init__(self, path):
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, user TEXT NOT NULL, course TEXT NOT NULL, amount INTEGER NOT NULL, currency TEXT NOT NULL, state TEXT NOT NULL, version INTEGER NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS payment_events (event_id TEXT PRIMARY KEY, order_id TEXT NOT NULL, payload_hash TEXT NOT NULL)')

    def create(self, order, user, course, amount, currency):
        if not all(isinstance(x, str) and x for x in (order, user, course, currency)) or type(amount) is not int or amount <= 0:
            raise ValueError('invalid order')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)', (order, user, course, amount, currency, 'pending', 0))

    def apply_snapshot(self, order, amount, currency, state, version):
        """Apply a trusted mock provider snapshot with a per-order monotonic version."""
        if (not isinstance(order, str) or not order.strip()
                or type(amount) is not int or amount <= 0
                or not isinstance(currency, str) or not currency.strip()
                or state not in ('pending', 'paid', 'refunded')
                or type(version) is not int or version <= 0):
            raise ValueError('invalid snapshot')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT amount, currency, state, version FROM orders WHERE id = ?', (order,)).fetchone()
            if not row or row[0] != amount or row[1] != currency:
                raise ValueError('order mismatch')
            if version < row[3]:
                return False
            if version == row[3]:
                if state != row[2]:
                    raise ValueError('conflicting version')
                return False
            # This lab models full refunds as terminal. Unexpected reversals
            # need reconciliation rather than silently restoring access.
            if state not in {'pending': {'pending', 'paid', 'refunded'},
                             'paid': {'paid', 'refunded'},
                             'refunded': {'refunded'}}[row[2]]:
                raise ValueError('unexpected state transition')
            db.execute('UPDATE orders SET state = ?, version = ? WHERE id = ?', (state, version, order))
            return True

    def has_access(self, user, course):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT 1 FROM orders WHERE user = ? AND course = ? AND state = 'paid' LIMIT 1", (user, course)).fetchone() is not None

    def apply_provider_event(self, event_id, payload_hash, order, amount, currency, state, version):
        """Atomically deduplicate one already-authenticated mock provider event."""
        if (not isinstance(event_id, str) or not event_id.strip()
                or not isinstance(payload_hash, str) or len(payload_hash) != 64
                or not isinstance(order, str) or not order.strip()
                or type(amount) is not int or amount <= 0
                or not isinstance(currency, str) or not currency.strip()
                or state not in ('pending', 'paid', 'refunded')
                or type(version) is not int or version <= 0):
            raise ValueError('invalid provider event')

        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            duplicate = db.execute('SELECT order_id, payload_hash FROM payment_events WHERE event_id = ?', (event_id,)).fetchone()
            if duplicate:
                if duplicate != (order, payload_hash):
                    raise ValueError('event id conflict')
                return False

            row = db.execute('SELECT amount, currency, state, version FROM orders WHERE id = ?', (order,)).fetchone()
            if not row or row[0] != amount or row[1] != currency:
                raise ValueError('order mismatch')
            if version == row[3] and state != row[2]:
                raise ValueError('conflicting version')
            if state not in {'pending': {'pending', 'paid', 'refunded'},
                             'paid': {'paid', 'refunded'},
                             'refunded': {'refunded'}}[row[2]] and version > row[3]:
                raise ValueError('unexpected state transition')

            db.execute('INSERT INTO payment_events VALUES (?, ?, ?)', (event_id, order, payload_hash))
            if version <= row[3]:
                return False
            db.execute('UPDATE orders SET state = ?, version = ? WHERE id = ?', (state, version, order))
            return True
