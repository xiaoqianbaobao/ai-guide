"""Offline teaching example: expiry checked at the simulated downstream write boundary.

Not a production authorization protocol. The caller and downstream share a demo
key; no network, user authentication, revocation, or key rotation is implemented.
"""
from contextlib import closing
import hashlib
import hmac
import json
import re
import sqlite3
import time


def _message(tenant, operation_id, text, expires_at):
    if not all(isinstance(value, str) and value.strip() for value in (tenant, operation_id, text)):
        raise ValueError('tenant, operation ID and text are required')
    if type(expires_at) is not int:
        raise ValueError('expiry must be an integer timestamp')
    return json.dumps([tenant, operation_id, text, expires_at], ensure_ascii=False,
                      separators=(',', ':')).encode('utf-8')


def sign_intent(key, tenant, operation_id, text, expires_at):
    """Stand-in for a trusted issuer that has already approved this exact intent."""
    return hmac.new(key, _message(tenant, operation_id, text, expires_at), hashlib.sha256).hexdigest()


class AuthorizedDownstream:
    def __init__(self, path, key, clock=time.time):
        self.path, self.key, self.clock = path, key, clock
        with closing(sqlite3.connect(path)) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS tickets (operation_id TEXT PRIMARY KEY, tenant TEXT NOT NULL, text TEXT NOT NULL)')

    def create(self, tenant, operation_id, text, expires_at, signature):
        expected = sign_intent(self.key, tenant, operation_id, text, expires_at)
        if not isinstance(signature, str) or not re.fullmatch(r'[0-9a-f]{64}', signature) or not hmac.compare_digest(expected, signature):
            raise PermissionError('invalid authorization')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            existing = db.execute('SELECT tenant, text FROM tickets WHERE operation_id = ?', (operation_id,)).fetchone()
            if existing:
                if existing != (tenant, text):
                    raise ValueError('operation ID already used for another intent')
                return {'receipt': operation_id, 'replayed': True}
            # The check and simulated side effect are under the same SQLite write lock.
            # This defines expiry at the check, not a guarantee about commit wall time.
            if self.clock() >= expires_at:
                raise PermissionError('authorization expired')
            db.execute('INSERT INTO tickets VALUES (?, ?, ?)', (operation_id, tenant, text))
            return {'receipt': operation_id, 'replayed': False}

    def lookup(self, tenant, operation_id):
        """Local teaching lookup; tenant argument is not authenticated here."""
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute('SELECT tenant, text FROM tickets WHERE operation_id = ?', (operation_id,)).fetchone()
        if row is None or row[0] != tenant:
            return None
        return {'receipt': operation_id, 'digest': hashlib.sha256(row[1].encode('utf-8')).hexdigest()}
