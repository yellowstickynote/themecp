# ThemeCP

Timed practice rounds for competitive programming. A round is four unseen Codeforces problems at the
player's level. People submit on Codeforces as usual; the app reads their submissions through the public
API, scores the round, moves their level up or down and estimates a rating. There is also a study roadmap,
a group page comparing members, and an upsolve list. A small team shares one deployment.

`README.md` is the user documentation (rules, setup, settings, roadmap format). This file is for working
on the code.

## Commands

```sh
python3 -m unittest                              # all tests: a few seconds, offline, no .env needed
python3 -m unittest tests.test_rounds            # one file
python3 -m unittest tests.test_rounds.RoundTest.test_hardcore_round_changes_nothing
python3 server.py                                # http://127.0.0.1:8000, uses the real database (see below)
python3 server.py --replay                       # recompute everyone's estimates after tuning rating.py
python3 analyze.py --dry-run                     # preview levels.csv; without --dry-run it overwrites the file
npx vercel deploy --prod                         # deploy; only when asked
systemctl --user restart themecp                 # if the systemd service is installed, after a code change
```

There is no build step, linter or package manager.

## Careful: real data

- **`python3 server.py` uses the Turso database in `.env`.** The setup in the README gives the deployed app
  the same database, so assume that anything done locally (logging in, starting rounds, ticking the roadmap,
  `--replay`) changes the team's live data. Even starting the server runs the schema against it.
- To try something safely, use the tests, or set `config.TEST_DB` to a throwaway SQLite path before
  `store.init()`. That bypasses Turso completely:

  ```sh
  python3 -c "from themecp import config, store, web; config.TEST_DB='/path/to/scratch.db'; store.init(); web.serve()"
  ```

  Codeforces calls are still real there. Port 8000 may be taken by the running service. If you change
  `config.PORT`, do it before `serve()`: the Host check uses it too.
- Never commit or print `.env*`, `themecp.db*`, `data.json*` or `roadmap.json.*`. They hold secrets or
  personal data and are gitignored. The local `themecp.db*` files are leftovers and backups from before
  Turso; the app doesn't read them. Don't delete them without asking.
- The repo is public and the app has no passwords, so don't write the deployment's address in it.

## Constraints

- Server: Python 3.11+ **standard library only**. No pip packages, no framework.
- Browser: plain HTML, CSS and JavaScript. No npm packages, no bundler.
- The same code runs as a local threaded server and as a Vercel function. Don't rely on background threads,
  scheduled work, local files for storage, or memory surviving between requests. Module-level caches
  (`cf._cache`, `turso._idle`) are only optimisations.

## Layout

| Path | Role |
|---|---|
| `server.py` | Local entry point, and `--replay` |
| `api/index.py`, `vercel.json` | Vercel entry point: every path is rewritten to one function |
| `themecp/config.py` | `.env` loading, paths, port, time zone, topics, the level table |
| `themecp/cf.py` | Codeforces API client, cached problem and contest lists, problem keys and URLs |
| `themecp/judge.py` | Submissions to results and penalties. **Pure** |
| `themecp/rating.py` | Performance and estimated rating. **Pure** |
| `themecp/rounds.py` | Login, starting, checking and closing rounds, replay, upsolves |
| `themecp/roadmap.py` | Roadmap page data, next step, and its actions |
| `themecp/store.py` | Schema and all SQL. The only module that knows the tables |
| `themecp/turso.py` | Imitates the parts of `sqlite3` that `store.py` uses, over Turso's web API |
| `themecp/views.py` | Builds the JSON each page reads |
| `themecp/web.py` | Routes, cookie, request handler, local server |
| `static/` | `index.html`, `app.js`, `style.css`: the whole frontend |
| `levels.csv` | 109 levels: `performance` and the four problem ratings `p1` to `p4` |
| `analyze.py` | Standalone script that rebuilds `levels.csv` from Codeforces data |
| `roadmap.json` | The roadmap the app reads. Optional: without it the page is hidden |
| `ROADMAP.md` | The same roadmap for reading. No generator in the repo, so keep the two in step |
| `docs/` | README screenshots, showing an invented account |

Keep `judge.py` and `rating.py` free of network and storage, and keep SQL out of everything but `store.py`.

## How a request works

`web.Handler` looks paths up in tables:

- `PAGES`: the static files, listed one by one. A new static file must be added here.
- `GETS`: path to a view, called as `view(handle)`.
- `POSTS`: path to `(action, view)`. It runs `action(handle, body)`, then answers with `view(handle)`, so
  every change returns the fresh page data. `roadmap.ACTIONS` is mounted under `/api/roadmap/`.
- `/api/login`, `/api/logout` and `/api/profile?handle=` are handled separately.

Identity is only the `handle` cookie, checked against the users table. Everything but the play state and
login needs a known handle. Any member may view another's profile.

**Errors:** raise `ValueError("Message for the user.")` for anything the user should see (400, shown on the
page). Other exceptions are logged and become a generic 500.

**Request checks:** POSTs must have `Content-Type: application/json`. Locally the `Host` header must be
`127.0.0.1` or `localhost` with the port. Both keep other websites from reaching the server; don't loosen them.

## Life of a round

1. `rounds.start` finds the level (typed, saved, or from the Codeforces rating), excludes every problem the
   player ever submitted to or had in a round, and picks four. Problem metadata is saved at this point.
2. The browser posts `/api/check` every 10 seconds during a round. `rounds.check` fetches submissions, calls
   `judge`, and saves.
3. It closes when time is up, all four are solved, a hardcore round has a wrong answer, or the player ends
   it, **but not while a submission is still testing**. `ending` remembers a request to end early.
4. Closing sets the new level, then `replay` recomputes the player's whole estimate history.

Nothing runs in between. Codeforces keeps the submission times, so checking late gives the same result.
Opening the Group page calls `check_overdue`, which scores rounds of people who left.

Rules that must keep holding:

- All four solved: one level up. Anything else, ending early included: one down. Limits are 1 and `config.TOP`.
- **Hardcore rounds change neither level nor rating**, and are left out of statistics (`views.counted`).
  Their `performance` and estimates are `None`.
- One open round per player, enforced by the unique index `one_open_round`.
- Two tabs may check at once: only the first can close a round. `save_round` returns `False` for the other,
  through `WHERE finished IS NULL`.
- **Ratings and names of an open round are never sent to the browser** (`views.play`), nor its problems to
  the group page.
- Penalty is the accept minute plus 20 per wrong answer, for solved problems only. Compilation errors and
  skipped submissions are free; submissions after the accept are ignored.

## Data

A round in memory is a dict: the keys of `ROUND_COLUMNS`, plus `problems`, `solved` (a list of keys),
`stats` (by key; absent until first judged) and sometimes `submissions`. Dict keys differ from column names
in places: `start` is `start_time`, `end` is `end_time`, `to` is `level_after`.

- A problem key is contest id plus index, such as `1257A` (`cf.key`). Roadmap ids are different:
  `cf:1117C`, `cses:1085`, `own:3`, `read:<link>`, `task:<text>`.
- Times are Unix seconds. Those ending in `_s` are durations in seconds, mostly from the round's start.
  A stat's `time` is the accept **minute**.
- Handles compare without case and are stored in Codeforces' own spelling. Use the stored one.
- Days are decided in `config.TZ` (Tunisia, UTC+1), not UTC.
- The `results` view has one row per problem of every finished round, for analysis.

**Changing the schema:** `store.init()` runs `SCHEMA` at every start, and everything in it is
`IF NOT EXISTS`. New tables appear by themselves, but edits to an existing table or view **do nothing** on the
live database. Those need a one-off migration (`ALTER TABLE`, or `DROP VIEW`), agreed with the user and backed
up first: `turso db shell <database> .dump > backup.sql`. For a new round field, update `SCHEMA` and
`ROUND_COLUMNS` (also `BOOLEANS` if it is one); for a result field, `STAT_COLUMNS`.

**The Turso adapter**

- `with store.db() as c:` is one transaction. An exception undoes all of it.
- Writes queue up and travel together. A read after a write, or using `rowcount` or `lastrowid`, sends the
  queue. Each round trip costs time, so batch work and avoid queries in loops.
- A statement is treated as a write only if its first word is `INSERT`, `UPDATE`, `DELETE` or `REPLACE`.
  Don't start a write with `WITH`.
- Rows are dicts: use names, not positions. Tests get `sqlite3.Row`, which also allows positions, so such a
  mistake would pass there. If you use another `sqlite3` feature, add it to `turso.py` and `test_turso.py`.

## Codeforces API

`cf.api` makes one call at a time, two seconds apart, and retries only when rate limited. So starting a round
takes several seconds, and every extra call is felt. The lock works per process, not across Vercel instances.
Only a handle is ever sent. `problemset()` is cached for an hour.

## Rating

The constants in `rating.py` were fitted to 42,500 results from real rounds; its docstring explains the
model. Don't adjust them casually. After a change, past rounds need `python3 server.py --replay` with the app
stopped, which rewrites live data: ask first. The three parts from `breakdown` must add up to the performance.

## Roadmap

- Everything is ticked by hand. **A unit is done only when marked done**; ticking all its problems never does
  it. A unit is never both done and skipped.
- Progress is stored by problem id, link, task text and unit title. Renaming any of these in `roadmap.json`
  orphans people's ticks.
- A tick without a date (`at` is NULL) means "solved before the roadmap": it counts as done but doesn't start
  the unit.
- Return problems come back `weeks` after the unit was marked done, or on their `due` date if it was only
  started. Their topic is hidden on purpose, so don't reveal the unit.
- Hints (`variation`, `sign`) give the technique away and stay hidden until asked for.

## Frontend

- `app.js` is one script with sections per page. Pages are hash routes (`#play`, `#profile/<handle>`), each a
  `v-<name>` div and an `n-<name>` link, listed in `views` and shown by `route()`.
- Pages are drawn by setting `innerHTML` from template strings. **Pass all outside text through `esc()`**:
  handles, problem names, links, notes, topics.
- Reuse the helpers: `rc` (rating in its rank color), `hl` (handle linking to its profile), `delta`,
  `change`, `plural`, `when`, `day`, `say` (the message line).
- The roadmap uses delegated events with `data-*` attributes. Hints and notes avoid a redraw, because that
  would lose text being typed.
- Polling: every 10 seconds in a round, every minute otherwise, and not in a hidden tab.
- Colors are CSS variables with a dark and a light set. Change both, and keep text at 4.5:1 contrast or more.
  Check narrow screens too (breakpoint at 40rem).

There are no frontend tests, so look at the page in a browser after changing it.

## Tests

- `helpers.TempDB` gives each test its own SQLite file. `helpers.meta` builds a problem.
- `test_rounds.py` plays whole rounds against `FakeCodeforces`; `test_web.py` sends real HTTP requests to a
  local server; `test_turso.py` runs the adapter against a fake Turso.
- `rounds.py` imports `api`, `problemset` and `problem_meta` by name, so patch them **on `rounds`**, not on `cf`.
- Tests must never reach Codeforces or Turso.
- Test names are sentences saying what should happen. Add one for each new behaviour or fixed bug.

## Deploying

Vercel isn't connected to Git: pushing doesn't deploy. `vercel.json` lists the extra files bundled with the
function (`static/`, `levels.csv`, `roadmap.json`), so a new data file read at run time must be added to
`includeFiles`. `.vercelignore` keeps tests, docs and private files out. `TURSO_URL` and `TURSO_TOKEN` are set
as environment variables in Vercel.

## Conventions

- Small, plain code: short functions, few abstractions, no speculative options. Match the surrounding style,
  including the compact JavaScript and lines up to about 120 characters.
- Docstrings and comments say why, in plain words. So does text in the interface: short and friendly.
- Update `README.md` when something users see changes, and this file when something here stops being true.
- Work happens on `main`. Commit each finished, tested change separately, with a short subject saying what
  changed, prefixed with the page if it helps (`Roadmap: hide the hints until asked for`).
- Push and deploy only when asked for that change.
