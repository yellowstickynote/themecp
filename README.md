# ThemeCP

ThemeCP is a small app for practising competitive programming. It gives you four
[Codeforces](https://codeforces.com) problems you have never tried, at your level, and starts a
clock. You solve them on Codeforces as usual. The app watches your submissions, scores the round,
makes the next one harder or easier, and keeps track of how you're doing.

Put it online for free and a small team can use it by opening a link: everyone has their own rounds and
roadmap, and a Group page compares you. It also runs on your own computer.

**Invited to a team's ThemeCP?** There is nothing to install. Open the link you got and go to
[Your first round](#your-first-round).

![A round in progress: the clock, four problems, two of them solved](docs/round.png)

*The screenshots show an invented account.*

**Contents:** [Why](#why-practise-this-way) · [Install](#installation) · [First round](#your-first-round) ·
[How it works](#how-a-round-works) · [The pages](#the-pages) · [Roadmap](#roadmap-optional) ·
[Estimated rating](#estimated-rating) · [Your data](#your-data) · [Settings](#settings) ·
[Problems?](#troubleshooting) · [The code](#the-code)

## Why practise this way

- **No choosing.** Picking problems yourself takes time and tends towards what you already like.
- **The right difficulty.** Each round goes from a warm-up to a problem at the edge of your level,
  and the level follows your results.
- **Contest conditions.** A clock, a penalty for wrong answers, and no hints: the problem ratings
  and names stay off the round page until it's over.
- **Nothing gets lost.** Problems you miss wait on a list until you solve them.

The idea of ThemeCPs comes from pwned's Codeforces post
[Train Better with ThemeCPs](https://codeforces.com/blog/entry/136704). This is a separate app.

**New to the words?**

| Word | Meaning |
|---|---|
| Codeforces | A website with programming contests and thousands of problems. It tests your code automatically |
| Handle | Your username there |
| Rating | A number for how strong a contestant is, or how hard a problem is. Problems go from 800 (easiest) to 3500 |
| Accepted | Your program passed all the tests, so the problem is solved |
| Penalty | Minutes added up over a contest. With equal solves, less is better |
| Upsolving | Solving a problem after the contest that you missed during it |

## Installation

You need:

- **Python 3.11 or newer.** No other packages.
- **A [Codeforces account](https://codeforces.com/register)**, to submit your solutions.
- **An internet connection**, because problems and results come from Codeforces.

### 1. Check Python

Open a terminal (on Windows: PowerShell) and run:

```sh
python3 --version    # Linux and macOS
py --version         # Windows
```

If it's missing or older than 3.11, get it from [python.org](https://www.python.org/downloads/) or
your system's package manager.

### 2. Download ThemeCP

With git:

```sh
git clone https://github.com/yellowstickynote/themecp.git
cd themecp
```

Without git: on the [GitHub page](https://github.com/yellowstickynote/themecp), choose
**Code → Download ZIP**, extract it, and open a terminal in the extracted folder.

### 3. Create the database

Your rounds are saved in a free [Turso](https://turso.tech) database:

1. Create an account and a database there.
2. On the database's own page, create a token with read and write access.
3. Put both in a file named `.env` next to `server.py`. Git ignores it:

   ```
   TURSO_URL=libsql://your-database.turso.io
   TURSO_TOKEN=your-token
   ```

### 4. Start it

```sh
python3 server.py    # Linux and macOS
py server.py         # Windows
```

It prints `Open http://127.0.0.1:8000  (Ctrl+C to stop)`. Open <http://127.0.0.1:8000> in your
browser. Keep the terminal open while you use the app, and press Ctrl+C there to stop it.

The rest of this page writes `python3`; on Windows, use `py`.

### Optional: start it automatically (Linux)

On Linux with systemd, the app can run in the background from the moment you log in:

1. In `themecp.service`, set `WorkingDirectory` to the folder you downloaded. It says
   `%h/work/themecp`, where `%h` is your home folder.
2. Install and start it:

   ```sh
   mkdir -p ~/.config/systemd/user
   cp themecp.service ~/.config/systemd/user/
   systemctl --user enable --now themecp
   ```

Other useful commands:

```sh
systemctl --user restart themecp          # after changing the code or settings
journalctl --user -u themecp -f           # see what it prints
systemctl --user disable --now themecp    # stop it and don't start it again
```

### Put it online for your team

[Vercel](https://vercel.com)'s free Hobby plan is enough. You need [Node.js](https://nodejs.org) for its
command-line tool. After steps 1 to 3, in the ThemeCP folder:

```sh
npx vercel login
npx vercel link
npx vercel env add TURSO_URL production      # paste the same values as in .env
npx vercel env add TURSO_TOKEN production
npx vercel deploy --prod                     # also after every change
```

It prints the address to share. In `vercel.json`, `regions` is set to Frankfurt (`fra1`): choose the
[region](https://vercel.com/docs/regions) closest to your database.

**There are no passwords.** Anyone who has the address can log in under any handle, so share it only with
your team.

### Updating

Stop the app, run `git pull` in its folder, and start it again. Your data stays. If you downloaded
the ZIP, extract the new one and copy `.env` (and `roadmap.json`, if you changed it) into it.

### Uninstalling

Delete the folder. If you set up the Linux service, run the `disable` command above first and
delete `~/.config/systemd/user/themecp.service`.

## Your first round

1. **Log in.** Type your Codeforces handle. There's no password: the app only reads what is public
   on Codeforces.
2. **Choose the round.** Leave the level empty to get one that fits your Codeforces rating. One
   hour and no topic are good defaults.
3. **Start.** Picking problems takes several seconds. Then the clock runs.
4. **Solve.** Each link opens a problem on Codeforces. Submit there, with the account you logged in
   with. Results show up in the app by themselves, usually within seconds of the verdict.
5. **Finish.** The round ends when all four are solved or time is up. You can also end it early.
6. **Upsolve.** Go back to the ones you missed, without a clock.

![After a round: the settings for the next one, and the result of the last](docs/result.png)

## How a round works

**The problems.** You never get a problem you have submitted to or had in an earlier round. They
come from recent contests (Codeforces contest number 1000 and up). If you choose a topic, all four
have that Codeforces tag; "Random theme" chooses the topic for you.

**The level** sets the four ratings. There are 109 levels, listed in [`levels.csv`](levels.csv):

| Level | A | B | C | D | Starting level for a Codeforces rating of |
|---|---|---|---|---|---|
| 1 | 800 | 800 | 800 | 900 | below 950 |
| 5 | 800 | 800 | 900 | 1100 | 1100, or no rating |
| 13 | 800 | 800 | 1100 | 1400 | 1400 |
| 21 | 800 | 1000 | 1300 | 1600 | 1600 |
| 33 | 900 | 1200 | 1500 | 1900 | 1900 |
| 53 | 1300 | 1600 | 2000 | 2400 | 2400 |

**Up or down.** Solve all four and you go up one level. Otherwise you go down one, also when you end
the round early. You can type another level before any round.

**Penalty** works as in ICPC contests. Each solved problem costs the minute you solved it plus 20
for every wrong submission before that. Unsolved problems cost nothing, and compilation errors are
free. For example:

| Problem | What happened | Penalty |
|---|---|---|
| A | Solved at minute 4 | 4 |
| B | One wrong submission, solved at minute 15 | 15 + 20 = 35 |
| C | Two wrong submissions, never solved | 0 |
| D | Not tried | 0 |
| | **Total** | **39** |

**Hardcore rounds** end at the first wrong submission. They are for practising care: they don't
change your level, rating or statistics.

**Closing the browser is fine.** During a round the page checks Codeforces every 10 seconds. If you leave,
the round is scored the next time you open the app, or when a teammate opens the Group page. The result is
the same, because Codeforces records when you submitted. The clock doesn't stop in the meantime.

## The pages

| Page | What it's for |
|---|---|
| **Play** | Start a round, see the clock and your results |
| **Roadmap** | Follow a study plan. A [ready one](#roadmap-optional) is included |
| **Group** | Everyone side by side: ratings, topics, recent rounds and who is playing. Click a handle to open their profile |
| **Profile** | Your estimated rating over time, and how often you solve each rating and topic. The logo next to the name opens the Codeforces profile |
| **History** | Every round. Hover over a problem for its name and how long you took, or over a performance to see what it's made of |
| **Upsolve** | Problems you missed. Opening the page checks Codeforces and takes off the ones you've solved since |

![The Group page: members, their ratings over time and topics](docs/group.png)

![The Profile page: statistics and the rating graph](docs/profile.png)

![The History page: one line per round](docs/history.png)

## Roadmap (optional)

Rounds train you to solve under pressure. The Roadmap page is for learning topics in between: it
shows one next step, the current unit, a note to yourself, and how far you are in each unit.

![The Roadmap page: the next step and the first unit](docs/roadmap.png)

**A ready one is included:** 26 units from January to November 2027, towards the Africa & Arab
Collegiate Programming Championship (ACPC). Read it in [ROADMAP.md](ROADMAP.md), or open Roadmap in the
app, which uses [`roadmap.json`](roadmap.json).

**How to use it**

- You tick everything by hand. The app doesn't look up whether you solved a roadmap problem.
- ★ means core or must read, ☆ means optional. Click a star to change it.
- Hints are hidden. Show one with **Show hint**, or all of them with **Show all hints**.
- A unit is done when you mark it done, with **Mark this unit done**. Ticking its problems doesn't do that,
  so finish the reading first. You can skip units, work on them in any order,
  and add your own problems by link.
- Return problems come back some weeks after you finish a unit, without saying which topic they
  belong to, to see whether you still recognise it.

<details>
<summary><b>Writing your own roadmap</b></summary>

Edit or replace `roadmap.json`. Delete it to hide the page. The smallest useful example:

```json
{"units": [{"n": 1, "title": "Binary search", "block": "A. Basics", "why": "Comes up everywhere.",
            "start": "2027-01-04", "end": "2027-01-10", "tasks": ["Write the template"],
            "links": {"Some site": [["Tutorial", "https://example.com/tutorial"]]},
            "variations": [{"id": "cses:1085", "name": "Array Division", "url": "https://cses.fi/problemset/task/1085",
                            "variation": "Smallest maximum", "sign": "How to recognise it",
                            "core": true, "rating": null}],
            "returns": [{"id": "cf:847E", "name": "Packmen", "url": "https://codeforces.com/contest/847/problem/E",
                         "rating": 1800, "due": "2027-01-31", "weeks": 3}]}],
 "pauses": [{"title": "Catch up", "start": "2027-01-11", "end": "2027-01-17"}]}
```

| Field | Meaning |
|---|---|
| `block` | The heading the unit is listed under |
| `links` | Reading, per site. The first site is starred, and so is any link with `true` as a third value |
| `variations` | The unit's problems. Each `id` must be unique |
| `sign` | What in a problem statement points to this technique |
| `core` | `true` for ★, `false` for ☆ |
| `returns` | Return problems. They come `weeks` after you finish the unit. If you only started the unit, they come on their `due` date |
| `pauses` | Weeks without a unit. Use `[]` for none |

Progress is stored by `id`, link and unit title, so changing those loses the ticks that belong to them.

</details>

## Estimated rating

After each round the app estimates what Codeforces rating your result was worth: your
**performance**. It has three parts:

- **Solves:** the rating that best explains which problems you solved, treating each problem as an
  opponent with its own rating.
- **Speed:** up to 100 points per problem, added if you were faster than contestants of your rating
  typically are and taken off if you were slower. Twice as fast or twice as slow counts in full.
- **Wrong answers:** 40 points per problem for each wrong answer fewer or more than typical.

Speed and wrong answers count in full on a problem that is an even match for you, and hardly at all
on one far below you.

Your **estimated rating** then moves a quarter of the way towards the performance. With an estimate
of 1500 and a performance of 1700, the new estimate is 1550. It starts from your Codeforces rating,
or from 1400 if you have none.

It's only an estimate, and it never changes your real Codeforces rating. The numbers behind it, in
[`themecp/rating.py`](themecp/rating.py), were measured on 42,500 results from 17 rated Codeforces
rounds. After changing them, stop the app and run `python3 server.py --replay` to recompute
everyone's past rounds.

## Your data

**It's in your own Turso database.** Besides Turso (and Vercel, if you put it
online), the app talks to Codeforces only, and sends it nothing except your handle. Keep `.env`
private: whoever has the token can read and change your data.

To back it up with the [Turso command line](https://docs.turso.tech/cli), run
`turso db shell your-database .dump > backup.sql`.

Each handle has its own rounds, rating and roadmap progress. A cookie remembers who you are in each browser.

**For your own analysis:** it's an SQLite database. The `results` view has one row per problem of every
finished round, with rating, tags, wrong answers, penalty and times:

```sh
turso db shell your-database "SELECT tags, avg(solved), avg(spent_s) / 60 FROM results GROUP BY tags"
```

`submissions` has every submission made during a round. The top of
[`themecp/store.py`](themecp/store.py) explains each table and column.

## Settings

There is no settings page. Restart the app after changing any of these:

| To change | Edit |
|---|---|
| How hard a level is | `levels.csv`: `p1` to `p4` are the four ratings, and `performance` decides who starts there |
| The port (8000) | `PORT` in `themecp/config.py` |
| When a new day starts | `TZ` in `themecp/config.py`. It is set to Tunisian time |
| The topics you can choose | `TOPICS` in `themecp/config.py`, with Codeforces tag names |
| How the rating is estimated | The constants at the top of `themecp/rating.py` |

`python3 analyze.py` rebuilds `levels.csv` from real Codeforces rounds, and overwrites it.
Add `--dry-run` to only see the result.

## Troubleshooting

| What you see | What to do |
|---|---|
| `python3: command not found` | Try `python` or `py`. Otherwise [install Python](https://www.python.org/downloads/) |
| `Address already in use` | Something already uses port 8000, perhaps another copy of ThemeCP: try opening <http://127.0.0.1:8000>. Otherwise change the port |
| "Codeforces didn't answer" | Check the spelling of your handle and whether [codeforces.com](https://codeforces.com) opens. It is sometimes down, often around contests |
| "Not enough unseen problems" | Few problems have that topic at that level. Choose another topic, or none |
| A solved problem isn't marked | Check that you submitted from the account you logged in with, before time ran out, and that Codeforces has finished testing |
| No Roadmap in the menu | `roadmap.json` must be in the same folder as `server.py` |
| Running it yourself, the page doesn't open under another name or from another device | Use exactly `http://127.0.0.1:8000` or `http://localhost:8000`. Other addresses are refused on purpose |

Still stuck? The terminal shows the details of an error. You can
[open an issue](https://github.com/yellowstickynote/themecp/issues) with them.

## The code

Plain Python from the standard library on the server, and plain HTML, CSS and JavaScript in the
browser, without a build step. The server judges a round
when someone looks at it, so nothing has to run in between:

```mermaid
flowchart LR
    B["Browser<br>static/"] <--> W["Server<br>web.py, views.py"]
    W <--> R["Rounds<br>rounds.py, judge.py, rating.py"]
    R <--> S[("Turso database<br>store.py, turso.py")]
    R <--> C["Codeforces API<br>cf.py"]
```

| Path | What it does |
|---|---|
| `server.py` | Starts the app |
| `themecp/config.py` | Paths, port, topics, levels |
| `themecp/cf.py` | Codeforces API and problem list |
| `themecp/judge.py` | Turns submissions into results and penalties |
| `themecp/rating.py` | Performance and estimated rating |
| `themecp/store.py` | The database: tables, reading, writing |
| `themecp/turso.py` | Talks to Turso over its web API |
| `themecp/rounds.py` | Logging in, starting and checking rounds, upsolves |
| `themecp/roadmap.py` | The Roadmap page: progress, next step, actions |
| `themecp/views.py` | The data each page shows |
| `themecp/web.py` | The web server, on Vercel or on your computer |
| `api/index.py`, `vercel.json` | Running it on Vercel |
| `static/` | The page itself |
| `levels.csv`, `analyze.py` | The levels, and the script that rebuilds them |
| `tests/` | Tests, including a whole round against a fake Codeforces |

Run the tests with `python3 -m unittest`. They don't need the internet.

## License

[MIT](LICENSE): use it, change it and share it, as long as you keep the license text.
