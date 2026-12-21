"""Turso (hosted SQLite) over its web API, with the parts of sqlite3 that store.py uses.

Writes wait in a queue and travel together, so saving a round takes a few requests rather than
one per statement. Turso keeps going after a failed statement, so every result is checked before
the commit.
"""
import http.client
import json
import sqlite3
from urllib.parse import urlparse

from . import config

WRITES = {"INSERT", "UPDATE", "DELETE", "REPLACE"}
_idle = []  # open HTTPS connections, reused because opening one is slow


def post(body):
    """Sends one pipeline request and returns Turso's answer."""
    headers = {"Authorization": "Bearer " + config.TURSO_TOKEN, "Content-Type": "application/json"}
    while True:
        try:
            conn, reused = _idle.pop(), True
        except IndexError:
            conn, reused = http.client.HTTPSConnection(urlparse(config.TURSO_URL).netloc, timeout=15), False
        try:
            conn.request("POST", "/v2/pipeline", json.dumps(body), headers)
            response = conn.getresponse()
            data = response.read()
        except (OSError, http.client.HTTPException) as e:
            conn.close()
            # An idle connection may have been closed meanwhile. Only a request that starts afresh
            # can be sent again: nothing it did was committed.
            if reused and not body.get("baton"):
                continue
            raise sqlite3.OperationalError(f"Turso didn't answer: {e!r}")
        _idle.append(conn)
        if response.status != 200:
            raise sqlite3.OperationalError(f"Turso answered {response.status}: {data[:200]!r}")
        return json.loads(data)


def encode(v):
    if v is None:
        return {"type": "null"}
    if isinstance(v, int):  # also True and False
        return {"type": "integer", "value": str(int(v))}
    if isinstance(v, float):
        return {"type": "float", "value": v}
    return {"type": "text", "value": str(v)}


def decode(v):
    return {"null": lambda x: None, "integer": int, "float": float}.get(v["type"], str)(v.get("value"))


def statement(sql, args=()):
    return {"type": "execute", "stmt": {"sql": sql, "args": [encode(a) for a in args]}}


def results(answer):
    """The result of each statement, or the first error."""
    for r in answer["results"]:
        if r["type"] == "error":
            e = r["error"]
            kind = sqlite3.IntegrityError if "CONSTRAINT" in (e.get("code") or "") else sqlite3.OperationalError
            raise kind(e["message"])
    return [r["response"].get("result") for r in answer["results"]]


class Cursor:
    def __init__(self, conn):
        self.conn, self.result, self.at = conn, None, 0

    def fetchall(self):
        if self.result is None:
            self.conn.flush()
        names = [c["name"] for c in self.result["cols"]]
        rows = [dict(zip(names, map(decode, row))) for row in self.result["rows"][self.at:]]
        self.at = len(self.result["rows"])
        return rows

    def fetchone(self):
        rows, at = self.fetchall(), self.at
        self.at = at - len(rows) + 1 if rows else at
        return rows[0] if rows else None

    def __iter__(self):
        return iter(self.fetchall())

    @property
    def rowcount(self):
        if self.result is None:
            self.conn.flush()
        return self.result["affected_row_count"]

    @property
    def lastrowid(self):
        if self.result is None:
            self.conn.flush()
        return int(self.result["last_insert_rowid"])


class Connection:
    """Reads go out at once. The first write opens a transaction, committed when the block ends."""

    def __init__(self):
        self.baton, self.queue = None, []

    def execute(self, sql, args=()):
        cursor = Cursor(self)
        if sql.split(None, 1)[0].upper() in WRITES:
            self.queue.append((cursor, statement(sql, args)))
        elif self.baton or self.queue:  # must see the writes before it
            self.queue.append((cursor, statement(sql, args)))
            self.flush()
        else:
            cursor.result = results(post({"requests": [statement(sql, args), {"type": "close"}]}))[0]
        return cursor

    def executemany(self, sql, rows):
        for args in rows:
            self.execute(sql, args)

    def executescript(self, sql):
        results(post({"requests": [{"type": "sequence", "sql": sql}, {"type": "close"}]}))

    def flush(self):
        if not self.queue:
            return
        queue, self.queue = self.queue, []
        first = [] if self.baton else [statement("BEGIN IMMEDIATE")]
        answer = post({"baton": self.baton, "requests": first + [s for _, s in queue]})
        self.baton = answer["baton"]
        for (cursor, _), result in zip(queue, results(answer)[len(first):]):
            cursor.result = result

    def finish(self, how):
        baton, self.baton = self.baton, None
        if baton:
            results(post({"baton": baton, "requests": [statement(how), {"type": "close"}]}))

    def __enter__(self):
        return self

    def __exit__(self, kind, *_):
        try:
            if kind is None:
                self.flush()
                return self.finish("COMMIT")
        except Exception:
            self.abandon()
            raise
        self.abandon()

    def abandon(self):
        self.queue = []
        try:
            self.finish("ROLLBACK")
        except sqlite3.Error:
            pass  # Turso drops an unfinished transaction by itself within seconds

    def close(self):
        pass
