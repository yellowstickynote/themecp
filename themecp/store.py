"""Saved data, in a Turso database (hosted SQLite).

In memory a round is a dict: its columns from the rounds table, plus
"problems" (Codeforces metadata, in slot order), "solved" (problem keys),
"stats" (results per problem key, once judged) and optionally "submissions".
This module is the only place that knows the tables.
"""
import json
import sqlite3
from contextlib import contextmanager

from . import config, turso
from .cf import key

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    handle          TEXT PRIMARY KEY COLLATE NOCASE,  -- Codeforces' own spelling
    level           INTEGER,
    first_rating    INTEGER,  -- Codeforces rating at first login; seeds the estimate
    estimate        INTEGER,  -- current estimated rating
    upsolve_checked INTEGER   -- last time Codeforces was checked for upsolves
);
CREATE TABLE IF NOT EXISTS problems (  -- Codeforces data, one row per problem
    contest_id      INTEGER NOT NULL,
    idx             TEXT NOT NULL,      -- the problem letter, such as A or D1
    name            TEXT,
    rating          INTEGER,
    type            TEXT,
    points          REAL,
    contest_name    TEXT,
    contest_type    TEXT,
    contest_start   INTEGER,            -- when the problem was first published
    contest_minutes INTEGER,
    PRIMARY KEY (contest_id, idx)
);
CREATE TABLE IF NOT EXISTS problem_tags (
    contest_id INTEGER NOT NULL,
    idx        TEXT NOT NULL,
    tag        TEXT NOT NULL,
    PRIMARY KEY (contest_id, idx, tag),
    FOREIGN KEY (contest_id, idx) REFERENCES problems
);
CREATE TABLE IF NOT EXISTS rounds (
    id              INTEGER PRIMARY KEY,
    handle          TEXT NOT NULL COLLATE NOCASE REFERENCES users (handle),
    level           INTEGER NOT NULL,
    level_after     INTEGER,            -- the level the round led to
    level_source    TEXT,               -- typed, saved or rating
    topic           TEXT,
    topic_choice    TEXT,               -- none, random or a topic
    hard            INTEGER NOT NULL DEFAULT 0,
    start_time      INTEGER NOT NULL,
    end_time        INTEGER NOT NULL,   -- when time runs out
    minutes         REAL NOT NULL,
    ending          INTEGER NOT NULL DEFAULT 0,  -- asked to end; closes once nothing is testing
    finished        INTEGER,            -- when it closed; NULL while open
    ended_by        TEXT,               -- all solved, time, ended early or busted
    busted          INTEGER NOT NULL DEFAULT 0,
    penalty         INTEGER,
    cf_rating       INTEGER,            -- Codeforces rating, max rating and rank at the start
    cf_max_rating   INTEGER,
    cf_rank         TEXT,
    estimate_before INTEGER,            -- estimated rating around the round; NULL for hardcore
    performance     INTEGER,
    estimate_after  INTEGER
);
CREATE INDEX IF NOT EXISTS rounds_by_user ON rounds (handle, start_time);
CREATE UNIQUE INDEX IF NOT EXISTS one_open_round ON rounds (handle) WHERE finished IS NULL;
CREATE TABLE IF NOT EXISTS round_problems (  -- a problem in a round, and how it went
    round_id        INTEGER NOT NULL REFERENCES rounds (id) ON DELETE CASCADE,
    slot            TEXT NOT NULL,      -- A to D
    contest_id      INTEGER NOT NULL,
    idx             TEXT NOT NULL,
    solved_by       INTEGER,            -- Codeforces solvers when picked
    solved          INTEGER NOT NULL DEFAULT 0,
    -- results, NULL until the round is first judged; times are seconds from the start
    wrong           INTEGER,            -- wrong answers before the accept
    time            INTEGER,            -- minute of the accept
    penalty         INTEGER,            -- 20 per wrong answer plus the accept minute
    accept_s        INTEGER,
    first_submit_s  INTEGER,
    attempts        INTEGER,
    compile_errors  INTEGER,
    after_accept    INTEGER,
    best_passed     INTEGER,            -- most tests passed by a rejected submission
    last_verdict    TEXT,
    solve_order     INTEGER,
    spent_s         INTEGER,            -- from the previous accept (or the start) to this accept
    debug_s         INTEGER,            -- from the first submission to the accept
    verdicts        TEXT,               -- JSON: verdict -> count, up to the accept
    PRIMARY KEY (round_id, slot),
    FOREIGN KEY (contest_id, idx) REFERENCES problems
);
CREATE TABLE IF NOT EXISTS submissions (
    id         INTEGER PRIMARY KEY,     -- Codeforces submission id
    round_id   INTEGER NOT NULL REFERENCES rounds (id) ON DELETE CASCADE,
    contest_id INTEGER NOT NULL,
    idx        TEXT NOT NULL,
    at         INTEGER NOT NULL,        -- seconds from the round start
    verdict    TEXT,
    lang       TEXT,
    testset    TEXT,
    passed     INTEGER,                 -- tests passed
    ms         INTEGER,
    bytes      INTEGER
);
CREATE TABLE IF NOT EXISTS upsolves (  -- missed problems later solved on Codeforces
    handle     TEXT NOT NULL COLLATE NOCASE REFERENCES users (handle),
    contest_id INTEGER NOT NULL,
    idx        TEXT NOT NULL,
    solved_at  INTEGER NOT NULL,        -- time of the first accept
    PRIMARY KEY (handle, contest_id, idx)
);
-- Roadmap progress, ticked by hand. Everyone has their own.
CREATE TABLE IF NOT EXISTS roadmap_items (
    handle TEXT NOT NULL COLLATE NOCASE REFERENCES users (handle),
    id   TEXT NOT NULL,                 -- cf:1117C, own:3, read:<link> or task:<text>
    done INTEGER,                       -- NULL until ticked or unticked
    at   INTEGER,                       -- when that was; NULL if solved before the roadmap
    core INTEGER,                       -- NULL: as in roadmap.json
    PRIMARY KEY (handle, id)
);
CREATE TABLE IF NOT EXISTS roadmap_skipped (
    handle TEXT NOT NULL COLLATE NOCASE REFERENCES users (handle),
    unit TEXT NOT NULL,                 -- the unit's title
    at   INTEGER NOT NULL,
    PRIMARY KEY (handle, unit)
);
CREATE TABLE IF NOT EXISTS roadmap_done (  -- units you marked done; ticking problems never does it
    handle TEXT NOT NULL COLLATE NOCASE REFERENCES users (handle),
    unit TEXT NOT NULL,                 -- the unit's title
    at   INTEGER NOT NULL,
    PRIMARY KEY (handle, unit)
);
CREATE TABLE IF NOT EXISTS roadmap_added (  -- problems you added
    id   INTEGER PRIMARY KEY AUTOINCREMENT,  -- never reused, so old ticks can't reappear
    handle TEXT NOT NULL COLLATE NOCASE REFERENCES users (handle),
    unit TEXT NOT NULL,
    name TEXT NOT NULL,
    url  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS roadmap_state (
    handle  TEXT PRIMARY KEY COLLATE NOCASE REFERENCES users (handle),
    current TEXT,                       -- title of the unit you chose
    note    TEXT,
    note_at INTEGER
);
-- One row per problem attempted in a finished round, with everything about it. For analysis.
CREATE VIEW IF NOT EXISTS results AS
SELECT r.handle, r.id AS round_id, r.start_time, r.minutes, r.level, r.topic, r.hard,
       r.cf_rating, r.estimate_before, r.performance,
       rp.slot, p.contest_id, p.idx, p.name, p.rating, p.contest_start, p.contest_type,
       (SELECT group_concat(tag, ',') FROM problem_tags t
         WHERE t.contest_id = p.contest_id AND t.idx = p.idx) AS tags,
       rp.solved_by, rp.solved, rp.wrong, rp.time, rp.penalty, rp.attempts, rp.compile_errors,
       rp.first_submit_s, rp.accept_s, rp.spent_s, rp.debug_s, rp.solve_order,
       rp.best_passed, rp.last_verdict,
       u.solved_at AS upsolved_at
  FROM round_problems rp
  JOIN rounds r ON r.id = rp.round_id
  JOIN problems p ON p.contest_id = rp.contest_id AND p.idx = rp.idx
  LEFT JOIN upsolves u ON u.handle = r.handle AND u.contest_id = p.contest_id AND u.idx = p.idx
 WHERE r.finished IS NOT NULL;
"""

# round dict key -> rounds column
ROUND_COLUMNS = {"handle": "handle", "level": "level", "to": "level_after",
                 "level_source": "level_source", "topic": "topic", "topic_choice": "topic_choice",
                 "hard": "hard", "start": "start_time", "end": "end_time", "minutes": "minutes",
                 "ending": "ending", "finished": "finished", "ended_by": "ended_by",
                 "busted": "busted", "penalty": "penalty", "cf_rating": "cf_rating",
                 "cf_max_rating": "cf_max_rating", "cf_rank": "cf_rank",
                 "estimate_before": "estimate_before", "performance": "performance",
                 "estimate_after": "estimate_after"}
BOOLEANS = {"hard", "ending", "busted"}
PROBLEM_COLUMNS = {"name": "name", "rating": "rating", "type": "type", "points": "points",
                   "contest_name": "contest_name", "contest_type": "contest_type",
                   "contest_start": "contest_start", "contest_minutes": "contest_minutes"}
STAT_COLUMNS = ["wrong", "time", "penalty", "accept_s", "first_submit_s", "attempts",
                "compile_errors", "after_accept", "best_passed", "last_verdict",
                "solve_order", "spent_s", "debug_s"]
SUBMISSION_COLUMNS = ["at", "verdict", "lang", "testset", "passed", "ms", "bytes"]


@contextmanager
def db():
    """A connection whose changes are committed together when the block ends."""
    if config.TEST_DB:
        conn = sqlite3.connect(config.TEST_DB, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")  # Turso's default
    else:
        conn = turso.Connection()
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init():
    if not config.TEST_DB and not (config.TURSO_URL and config.TURSO_TOKEN):
        raise SystemExit("Set TURSO_URL and TURSO_TOKEN in .env first. The README explains how.")
    with db() as c:
        c.executescript(SCHEMA)


# ---------- users ----------


def get_user(handle):
    with db() as c:
        row = c.execute("SELECT * FROM users WHERE handle = ?", (handle,)).fetchone()
    return dict(row) if row else None


def handles():
    with db() as c:
        return [r["handle"] for r in c.execute("SELECT handle FROM users ORDER BY handle")]


def add_user(handle, first_rating):
    """Adds a user if new. Returns the handle as stored (its first spelling)."""
    with db() as c:
        c.execute("INSERT OR IGNORE INTO users (handle, first_rating) VALUES (?, ?)", (handle, first_rating))
        return c.execute("SELECT handle FROM users WHERE handle = ?", (handle,)).fetchone()["handle"]


def update_user(handle, **fields):
    assert set(fields) <= {"level", "estimate", "upsolve_checked"}
    with db() as c:
        c.execute(f"UPDATE users SET {', '.join(f'{k} = ?' for k in fields)} WHERE handle = ?",
                  (*fields.values(), handle))


# ---------- rounds ----------

def save_round(rnd):
    """Inserts or updates a round with its problems, results and submissions, and moves the user to
    the level it led to. Sets rnd["id"]. Returns False, saving nothing, if the round was closed
    meanwhile: two tabs can check the same round at once, and only the first may close it."""
    values = {col: rnd.get(k) for k, col in ROUND_COLUMNS.items()}
    for k in BOOLEANS:
        values[ROUND_COLUMNS[k]] = int(bool(rnd.get(k)))
    with db() as c:
        if rnd.get("id") is None:
            cur = c.execute(f"INSERT INTO rounds ({', '.join(values)}) VALUES ({', '.join('?' * len(values))})",
                            tuple(values.values()))
            rnd["id"] = cur.lastrowid
        else:
            changes = ", ".join(f"{k} = max(ending, ?)" if k == "ending" else f"{k} = ?" for k in values)
            cur = c.execute(f"UPDATE rounds SET {changes} WHERE id = ? AND finished IS NULL",
                            (*values.values(), rnd["id"]))
            if not cur.rowcount:
                return False
        if rnd.get("finished") and not rnd.get("hard"):  # hardcore rounds leave the level alone
            c.execute("UPDATE users SET level = ? WHERE handle = ?", (rnd["to"], rnd["handle"]))
        stats, solved = rnd.get("stats") or {}, set(rnd.get("solved", []))
        for p in rnd["problems"]:
            ident = (p["contestId"], p["index"])
            meta = {col: p.get(k) for k, col in PROBLEM_COLUMNS.items()}
            c.execute(f"""INSERT INTO problems (contest_id, idx, {', '.join(meta)})
                          VALUES (?, ?, {', '.join('?' * len(meta))})
                          ON CONFLICT DO UPDATE SET {', '.join(f'{k} = excluded.{k}' for k in meta)}""",
                      (*ident, *meta.values()))
            c.executemany("INSERT OR IGNORE INTO problem_tags VALUES (?, ?, ?)",
                          [(*ident, t) for t in p.get("tags", [])])
            st = stats.get(key(p), {})
            result = {col: st.get(col) for col in STAT_COLUMNS}
            result["verdicts"] = json.dumps(st["verdicts"]) if "verdicts" in st else None
            c.execute(f"""INSERT OR REPLACE INTO round_problems
                          (round_id, slot, contest_id, idx, solved_by, solved, {', '.join(result)})
                          VALUES (?, ?, ?, ?, ?, ?, {', '.join('?' * len(result))})""",
                      (rnd["id"], p["slot"], *ident, p.get("solved_by"), int(key(p) in solved),
                       *result.values()))
        for s in rnd.get("submissions", []):
            contest_id, idx = split_key(s["problem"], rnd["problems"])
            c.execute(f"""INSERT OR REPLACE INTO submissions
                          (id, round_id, contest_id, idx, {', '.join(SUBMISSION_COLUMNS)})
                          VALUES (?, ?, ?, ?, {', '.join('?' * len(SUBMISSION_COLUMNS))})""",
                      (s["id"], rnd["id"], contest_id, idx, *(s.get(k) for k in SUBMISSION_COLUMNS)))
    return True


def split_key(k, problems):
    p = next(p for p in problems if key(p) == k)
    return p["contestId"], p["index"]


def _load(c, rows, submissions):
    """Builds round dicts for rounds rows, with three queries however many rounds."""
    rounds = {}
    for row in rows:
        rnd = {k: row[col] for k, col in ROUND_COLUMNS.items()}
        for k in BOOLEANS:
            rnd[k] = bool(rnd[k])
        rnd.update(id=row["id"], problems=[], solved=[], stats={})
        rounds[row["id"]] = rnd
    if not rounds:
        return []
    ids = ",".join(map(str, rounds))
    tags = {}
    for t in c.execute(f"""SELECT t.* FROM problem_tags t JOIN round_problems rp USING (contest_id, idx)
                           WHERE rp.round_id IN ({ids}) ORDER BY t.rowid"""):
        listed = tags.setdefault((t["contest_id"], t["idx"]), [])
        if t["tag"] not in listed:  # a problem in two rounds joins twice
            listed.append(t["tag"])
    for row in c.execute(f"""SELECT rp.*, {', '.join('p.' + col for col in PROBLEM_COLUMNS.values())}
                             FROM round_problems rp JOIN problems p USING (contest_id, idx)
                             WHERE rp.round_id IN ({ids}) ORDER BY rp.round_id, rp.slot"""):
        rnd = rounds[row["round_id"]]
        p = {"contestId": row["contest_id"], "index": row["idx"], "slot": row["slot"],
             "tags": tags.get((row["contest_id"], row["idx"]), []), "solved_by": row["solved_by"],
             **{k: row[col] for k, col in PROBLEM_COLUMNS.items()}}
        rnd["problems"].append(p)
        if row["solved"]:
            rnd["solved"].append(key(p))
        if row["attempts"] is not None:  # judged
            rnd["stats"][key(p)] = {**{k: row[k] for k in STAT_COLUMNS},
                                    "verdicts": json.loads(row["verdicts"] or "{}")}
    for rnd in rounds.values():
        rnd["solved"].sort()
        if not rnd["stats"]:
            del rnd["stats"]  # not judged yet
    if submissions:
        for rnd in rounds.values():
            rnd["submissions"] = []
        for s in c.execute(f"SELECT * FROM submissions WHERE round_id IN ({ids}) ORDER BY at, id"):
            rnd = rounds[s["round_id"]]
            rnd["submissions"].append({"id": s["id"], "problem": f'{s["contest_id"]}{s["idx"]}',
                                       **{k: s[k] for k in SUBMISSION_COLUMNS}})
    return list(rounds.values())


def open_rounds():
    """Everyone's open rounds."""
    with db() as c:
        return _load(c, c.execute("SELECT * FROM rounds WHERE finished IS NULL").fetchall(), submissions=True)


def open_round(handle):
    with db() as c:
        rows = c.execute("SELECT * FROM rounds WHERE finished IS NULL AND handle = ?", (handle,)).fetchall()
        found = _load(c, rows, submissions=True)
    return found[0] if found else None


def finished_rounds(handle, submissions=False):
    """A user's finished rounds, oldest first."""
    with db() as c:
        rows = c.execute("SELECT * FROM rounds WHERE handle = ? AND finished IS NOT NULL "
                         "ORDER BY start_time, id", (handle,)).fetchall()
        return _load(c, rows, submissions)


def used_problems(handle):
    """Keys of every problem any of the user's rounds has used."""
    with db() as c:
        return {f'{r["contest_id"]}{r["idx"]}' for r in c.execute(
            "SELECT contest_id, idx FROM round_problems JOIN rounds ON rounds.id = round_id WHERE handle = ?",
            (handle,))}


def save_estimates(handle, rounds, estimate):
    """Writes what rating.replay_estimates computed."""
    with db() as c:
        c.executemany("UPDATE rounds SET estimate_before = ?, performance = ?, estimate_after = ? WHERE id = ?",
                      [(r.get("estimate_before"), r.get("performance"), r.get("estimate_after"), r["id"])
                       for r in rounds])
        c.execute("UPDATE users SET estimate = ? WHERE handle = ?", (estimate, handle))


# ---------- upsolves ----------

def upsolved(handle):
    """Problem key -> time of the first accept, for missed problems solved later."""
    with db() as c:
        return {f'{r["contest_id"]}{r["idx"]}': r["solved_at"]
                for r in c.execute("SELECT * FROM upsolves WHERE handle = ?", (handle,))}


def add_upsolves(handle, solved):
    """solved: [(contest_id, idx, time of the first accept)]. Keeps times already saved."""
    with db() as c:
        c.executemany("INSERT OR IGNORE INTO upsolves VALUES (?, ?, ?, ?)",
                      [(handle, *s) for s in solved])


# ---------- roadmap ----------

def roadmap(handle):
    """A user's progress: ticks and moves by item id, skipped and done units, added problems, choice and note."""
    with db() as c:
        rows = lambda table, order: c.execute(f"SELECT * FROM {table} WHERE handle = ? ORDER BY {order}", (handle,))
        state = rows("roadmap_state", "handle").fetchone()
        return {"items": {r["id"]: dict(r) for r in rows("roadmap_items", "id")},
                "skipped": {r["unit"] for r in rows("roadmap_skipped", "unit")},
                "done": {r["unit"]: r["at"] for r in rows("roadmap_done", "unit")},
                "added": [dict(r) for r in rows("roadmap_added", "id")],
                **(dict(state) if state else {"current": None, "note": None, "note_at": None})}


def save_roadmap_item(handle, item, field, value, at=None):
    assert field in ("done", "core")
    with db() as c:
        c.execute("INSERT OR IGNORE INTO roadmap_items (handle, id) VALUES (?, ?)", (handle, item))
        c.execute(f"UPDATE roadmap_items SET {field} = ?, at = COALESCE(?, at) WHERE handle = ? AND id = ?",
                  (int(value), at, handle, item))


def close_roadmap_unit(handle, unit, how, on, at):
    """Marks a unit skipped or done (how), or takes that back. A unit is never both."""
    table = {"skipped": "roadmap_skipped", "done": "roadmap_done"}[how]
    with db() as c:
        if on:
            for other in ("roadmap_skipped", "roadmap_done"):
                c.execute(f"DELETE FROM {other} WHERE handle = ? AND unit = ?", (handle, unit))
            c.execute(f"INSERT INTO {table} (handle, unit, at) VALUES (?, ?, ?)", (handle, unit, at))
        else:
            c.execute(f"DELETE FROM {table} WHERE handle = ? AND unit = ?", (handle, unit))


def save_roadmap_state(handle, **fields):
    assert set(fields) <= {"current", "note", "note_at"}
    with db() as c:
        c.execute("INSERT OR IGNORE INTO roadmap_state (handle) VALUES (?)", (handle,))
        c.execute(f"UPDATE roadmap_state SET {', '.join(f'{k} = ?' for k in fields)} WHERE handle = ?",
                  (*fields.values(), handle))


def add_roadmap_problem(handle, unit, name, url):
    with db() as c:
        c.execute("INSERT INTO roadmap_added (handle, unit, name, url) VALUES (?, ?, ?, ?)", (handle, unit, name, url))


def remove_roadmap_problem(handle, number):
    with db() as c:
        c.execute("DELETE FROM roadmap_added WHERE handle = ? AND id = ?", (handle, number))
        c.execute("DELETE FROM roadmap_items WHERE handle = ? AND id = ?", (handle, f"own:{number}"))
