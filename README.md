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

## Estimated rating

Each problem is treated as an Elo opponent rated at its Codeforces rating, made
stronger the faster you solve it (capped) and weaker per wrong answer. A round's
performance is the rating that best explains its results; your estimate then moves
a quarter of the way toward it. The constants at the top of `themecp/rating.py`
are educated guesses, meant to be tuned on your own rounds.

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
| `themecp/views.py` | the JSON each page reads |
| `themecp/web.py` | HTTP server and background judge |
| `static/` | the page: HTML, CSS, JS |
| `tests/` | unit tests, and a whole round against a fake Codeforces |
