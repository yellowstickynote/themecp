# ThemeCP

Timed practice rounds of four unseen Codeforces problems at your level. The app
judges your submissions live, keeps your level and an estimated rating, and logs
everything about each problem for later analysis. It runs locally, uses only the
Python standard library (3.11 or newer), and needs internet access to codeforces.com.

## Run

```sh
python server.py           # then open http://127.0.0.1:8000
python server.py --replay  # recompute rating estimates after tuning themecp/rating.py
python -m unittest         # tests
python analyze.py          # rebuild levels.csv from real Codeforces rounds
```

To keep it running in the background, starting when you log in, install it as a
systemd user service:

```sh
cp themecp.service ~/.config/systemd/user/ && systemctl --user enable --now themecp
systemctl --user restart themecp   # after changing the code
journalctl --user -u themecp -f    # logs
```

## How a round works

- Log in with your Codeforces handle. It stays until you log out.
- Pick a level, a time and an optional topic. Four problems you have never
  submitted to are picked at the ratings in `levels.csv`.
- Solve them on Codeforces. Submissions are checked every 8 seconds.
- Solve all four to go up a level; otherwise you go down one.
- Penalty, ICPC style: 20 per wrong answer plus the minute of the accept.
  Compilation errors are free.
- Hardcore rounds end on the first wrong answer and don't change your level,
  rating or stats.

## Roadmap (optional)

Put a `roadmap.json` next to `server.py` and a Roadmap page appears. It shows one next
step, the current unit, a note for next time and all units with their progress. You
tick everything by hand; solves aren't looked up. Your `roadmap.json` isn't committed.

[ROADMAP.md](ROADMAP.md) is a ready one to read: 26 units towards ACPC 2027, from January to November.
[`roadmap.acpc-2027.json`](roadmap.acpc-2027.json) is the same for the app. To use it: `cp roadmap.acpc-2027.json roadmap.json`. To write your own:

```json
{"units": [{"n": 1, "title": "Binary search", "block": "A. Basics", "why": "Comes up everywhere.",
            "start": "2027-01-04", "end": "2027-01-10", "tasks": ["Write the template"],
            "links": {"Some site": [["Tutorial", "https://example.com/tutorial"]]},
            "variations": [{"id": "cses:1085", "name": "Array Division", "url": "https://cses.fi/problemset/task/1085",
                            "variation": "Smallest maximum", "sign": "How to recognise it",
                            "core": true, "rating": null, "before": false}],
            "returns": [{"id": "cf:847E", "name": "Packmen", "url": "https://codeforces.com/problemset/problem/847/E",
                         "rating": 1800, "due": "2027-01-31", "weeks": 3}]}],
 "pauses": [{"title": "Catch up", "start": "2027-01-11", "end": "2027-01-17"}]}
```

- A unit is done when its core problems (★) are ticked. You can skip it, click a star
  to make a problem core or optional (☆), and add your own by link.
- The first site under `links` is starred (★, must read), and so is any link with `true` as a
  third value. A unit counts as read once all its starred documents are ticked. Click a star to change it.
- Colors: not started, started, read, done (core problems ticked) and skipped.
- `before` marks problems solved earlier: they count until you untick them.
- Return problems come back `weeks` after you finish the unit, without naming it. If you
  started the unit but didn't finish it, they come on their `due` date.

## Estimated rating

A round's performance has three parts, shown on the result card and when you hover a
performance in the history:

- **Solves:** each problem is an Elo opponent at its Codeforces rating. This is the
  rating that best explains which ones you solved.
- **Speed:** a bonus for solving faster than contestants of your rating typically do,
  or a malus for slower: up to 100 points for twice as fast or twice as slow.
- **Wrong answers:** 40 points per wrong answer more or fewer than typical.

Speed and wrong answers count in full on a problem that is an even match for you, and
hardly at all on one far below you. Your estimate then moves a quarter of the way
toward the performance. The numbers in `themecp/rating.py` were measured on 42,500
results from 17 rated Codeforces rounds.

## Data

Everything is in `themecp.db` (SQLite, not committed). The `results` view has one
row per problem you attempted in a finished round, with its rating, tags, contest
date, wrong answers, penalty and timings:

```sh
sqlite3 themecp.db "SELECT tags, avg(solved), avg(spent_s) / 60 FROM results GROUP BY tags"
```

```python
import sqlite3, pandas as pd
df = pd.read_sql("SELECT * FROM results", sqlite3.connect("themecp.db"))
```

`submissions` keeps every submission made during a round. The schema, with a
comment on each column, is at the top of `themecp/store.py`.

## Code

| Path | What it does |
|---|---|
| `server.py` | entry point |
| `themecp/config.py` | paths, port, topics, levels |
| `themecp/cf.py` | Codeforces API and problem list |
| `themecp/judge.py` | submissions to results and penalties (pure) |
| `themecp/rating.py` | performance and rating estimate (pure) |
| `themecp/store.py` | SQLite schema, reads and writes |
| `themecp/rounds.py` | login, start, check, upsolve |
| `themecp/roadmap.py` | the roadmap page: progress, next step, actions |
| `themecp/views.py` | the JSON each page reads |
| `themecp/web.py` | HTTP server and background judge |
| `static/` | the page: HTML, CSS, JS |
| `tests/` | unit tests, and a whole round against a fake Codeforces |
