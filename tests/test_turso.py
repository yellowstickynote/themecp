"""The Turso adapter, against a stand-in that behaves like Turso's web API."""
import sqlite3
import unittest
from unittest import mock

from themecp import store, turso
from tests.helpers import meta


class FakeTurso:
    """Runs pipelines on an in-memory database and, like Turso, continues after a failed statement."""

    def __init__(self):
        self.db = sqlite3.connect(":memory:", isolation_level=None)
        self.db.execute("PRAGMA foreign_keys = ON")
        self.requests = 0

    def post(self, body):
        self.requests += 1
        out, closed = [], False
        for r in body["requests"]:
            result = None
            try:
                if r["type"] == "sequence":
                    self.db.executescript(r["sql"])
                elif r["type"] == "execute":
                    cur = self.db.execute(r["stmt"]["sql"], [turso.decode(a) for a in r["stmt"]["args"]])
                    result = {"cols": [{"name": c[0]} for c in cur.description or []],
                              "rows": [[turso.encode(v) for v in row] for row in cur.fetchall()],
                              "last_insert_rowid": str(cur.lastrowid), "affected_row_count": max(0, cur.rowcount)}
                closed = closed or r["type"] == "close"
                out.append({"type": "ok", "response": {"type": r["type"], "result": result}})
            except sqlite3.Error as e:
                code = "SQLITE_CONSTRAINT" if isinstance(e, sqlite3.IntegrityError) else "SQLITE_ERROR"
                out.append({"type": "error", "error": {"message": str(e), "code": code}})
        return {"baton": None if closed else "b", "results": out}


class TursoTest(unittest.TestCase):
    def setUp(self):
        self.fake = FakeTurso()
        self.addCleanup(self.fake.db.close)
        for target, name, value in [(turso, "post", self.fake.post), (store.config, "TURSO_URL", "x"),
                                    (store.config, "TURSO_TOKEN", "x")]:
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        store.init()

    def test_a_round_is_saved_in_few_requests_and_comes_back(self):
        store.add_user("Tester", 1500)
        rnd = {"handle": "Tester", "level": 5, "start": 1000, "end": 4600, "minutes": 60.0,
               "problems": [meta(1500, i, 1000, i, ["dp", "greedy"]) for i in "ABCD"],
               "submissions": [{"id": n, "problem": "1500A", "at": n, "verdict": "OK"} for n in range(1, 60)]}
        before = self.fake.requests
        store.save_round(rnd)
        self.assertLessEqual(self.fake.requests - before, 3)
        back = store.open_round("tester")
        self.assertEqual(back["problems"], rnd["problems"])
        self.assertEqual((back["id"], back["minutes"], len(back["submissions"])), (rnd["id"], 60.0, 59))

    def test_a_closed_round_is_not_saved_again(self):
        store.add_user("Tester", 1500)
        rnd = {"handle": "Tester", "level": 5, "start": 1000, "end": 4600, "minutes": 60, "to": 6,
               "problems": [meta(1500, "A", 1000, "A")]}
        store.save_round(rnd)
        rnd["finished"] = 4600
        self.assertEqual([store.save_round(rnd), store.save_round(rnd)], [True, False])

    def test_a_failed_statement_undoes_the_whole_block(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with store.db() as c:
                c.execute("INSERT INTO users (handle) VALUES ('a')")
                c.execute("INSERT INTO roadmap_state (handle) VALUES ('nobody')")  # no such user
                c.execute("INSERT INTO users (handle) VALUES ('b')")
        self.assertIsNone(store.get_user("a"))
        self.assertIsNone(store.get_user("b"))

    def test_an_exception_in_the_block_undoes_it(self):
        with self.assertRaises(KeyError):
            with store.db() as c:
                self.assertEqual(c.execute("INSERT INTO users (handle) VALUES ('a')").lastrowid, 1)
                raise KeyError
        self.assertIsNone(store.get_user("a"))

    def test_reads_see_earlier_writes_and_rows_come_one_by_one(self):
        with store.db() as c:
            c.executemany("INSERT INTO users (handle) VALUES (?)", [("a",), ("b",)])
            cur = c.execute("SELECT handle FROM users ORDER BY handle")
            self.assertEqual([cur.fetchone()["handle"], cur.fetchone()["handle"], cur.fetchone()], ["a", "b", None])
