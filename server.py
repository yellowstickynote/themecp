#!/usr/bin/env python3
"""Run:  python server.py   then open http://127.0.0.1:8000
      python server.py --backfill   adds problem metadata to rounds saved by older versions"""
import csv, json, math, os, random, re, sys, threading, time, traceback, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).parent
DATA, PAGE, PORT = HERE / "data.json", HERE / "static" / "index.html", 8000
TOPICS = ["greedy", "dp", "math", "constructive algorithms", "data structures",
          "brute force", "binary search", "graphs", "dfs and similar", "trees",
          "number theory", "combinatorics", "two pointers", "bitmasks",
          "strings", "sortings", "implementation", "dsu", "games", "geometry"]
lock, api_lock = threading.RLock(), threading.Lock()
_problemset = {"at": 0, "problems": [], "solved_by": {}, "contests": {}}

def api(method):
    with api_lock:
        try:
            with urllib.request.urlopen("https://codeforces.com/api/" + method, timeout=60) as r:
                data = json.load(r)
        except Exception:
            raise ValueError("Codeforces didn't answer. Check the handle and try again.")
        finally:
            time.sleep(2)  # API rate limit
    if data["status"] != "OK":
        raise ValueError(data.get("comment", "Codeforces API error"))
    return data["result"]

def problemset():
    """The full problem and contest lists are big and rarely change, so keep them for an hour."""
    if time.time() - _problemset["at"] > 3600:
        result = api("problemset.problems")
        _problemset["problems"] = result["problems"]
        _problemset["solved_by"] = {key(s): s["solvedCount"] for s in result["problemStatistics"]}
        _problemset["contests"] = {c["id"]: c for c in api("contest.list")}
        _problemset["at"] = time.time()
    return _problemset["problems"]

def problem_meta(p, slot):
    """Everything worth keeping about a problem, captured when the round starts."""
    problemset()
    c = _problemset["contests"].get(p["contestId"], {})
    return {"contestId": p["contestId"], "index": p["index"], "name": p.get("name"),
            "rating": p.get("rating"), "tags": p.get("tags", []), "slot": "ABCD"[slot],
            "points": p.get("points"), "type": p.get("type"),
            "solved_by": _problemset["solved_by"].get(key(p)),  # Codeforces solvers when picked
            "contest_name": c.get("name"), "contest_type": c.get("type"),
            "contest_start": c.get("startTimeSeconds"),  # when the problem was first published
            "contest_minutes": c["durationSeconds"] // 60 if "durationSeconds" in c else None}

def load():
    return json.loads(DATA.read_text()) if DATA.exists() else {"handle": None, "users": {}}

def save(data):
    tmp = DATA.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1))
    os.replace(tmp, DATA)  # atomic, so a crash can't leave half a file

def key(p):
    return f'{p.get("contestId")}{p.get("index")}'

def current_user(data):
    return data["users"].get((data["handle"] or "").lower(), {})

# Edit levels.csv to change the difficulty of any level.
LEVELS = {int(r["level"]): r for r in csv.DictReader((HERE / "levels.csv").open())}
TOP = max(LEVELS)

def ratings(level):
    return [int(LEVELS[level][f"p{i}"]) for i in range(1, 5)]

def start(body):
    mins = float(body.get("minutes") or 60)
    if not 0 < mins <= 600:
        raise ValueError("Time must be between 1 and 600 minutes.")
    with lock:
        data = load()
        handle = data["handle"]
        if not handle:
            raise ValueError("Log in first.")
        if any(u.get("round") for u in data["users"].values()):
            raise ValueError("A round is already open.")
        user = data["users"].setdefault(handle.lower(), {"level": None, "history": []})
        info = api(f"user.info?handles={handle}")[0]
        level = int(body.get("level") or user["level"] or 0)
        source = "typed" if body.get("level") else "saved" if level else "rating"
        if level < 1:
            rating = info.get("rating", 1100)
            level = max([n for n, r in LEVELS.items() if int(r["performance"]) <= rating], default=1)
        level = min(TOP, level)
        # Skip anything you've submitted to, and anything an earlier round already used.
        seen = {key(s["problem"]) for s in api(f"user.status?handle={handle}")}
        seen |= {key(p) for r in user.get("history", []) for p in r["problems"]}
        pool = [p for p in problemset()
                if p.get("contestId", 0) >= 1000 and "*special" not in p["tags"]
                and key(p) not in seen]
        choice = body.get("topic", "none")
        topics = ([None] if choice == "none" else
                  random.sample(TOPICS, len(TOPICS)) if choice == "random" else [choice])
        for topic in topics:
            picked = []
            for r in ratings(level):
                options = [p for p in pool if p.get("rating") == r and p not in picked
                           and (not topic or topic in p["tags"])]
                if not options:
                    break
                picked.append(random.choice(options))
            if len(picked) == 4:
                break
        else:
            raise ValueError("Not enough unseen problems. Try another topic or level.")
        now = int(time.time())
        user["level"] = level
        user["round"] = {
            "level": level, "topic": topic, "hard": bool(body.get("hard")),
            "start": now, "end": now + round(mins * 60), "solved": [],
            "minutes": mins, "topic_choice": choice, "level_source": source,
            "cf_rating": info.get("rating"), "cf_max_rating": info.get("maxRating"),
            "cf_rank": info.get("rank"),
            "problems": [problem_meta(p, i) for i, p in enumerate(picked)]}
        save(data)

def login(body):
    handle = str(body.get("handle", "")).strip()
    if not re.fullmatch(r"[\w.-]{1,24}", handle):
        raise ValueError("Enter a valid handle.")
    with lock:
        data = load()
        if data["handle"]:
            raise ValueError("Log out first.")
        info = api(f"user.info?handles={handle}")[0]  # fails if Codeforces has no such user
        handle = info["handle"]  # Codeforces' own spelling
        user = data["users"].setdefault(handle.lower(), {"level": None, "history": []})
        user.setdefault("first_rating", info.get("rating"))  # starts the estimate if there's no round yet
        data["handle"] = handle
        save(data)

def logout():
    with lock:
        data = load()
        if current_user(data).get("round"):
            raise ValueError("Finish or end the round before logging out.")
        data["handle"] = None
        save(data)

WRONG_PENALTY = 20
NOT_PENALIZED = {"COMPILATION_ERROR", "SKIPPED"}

def compact(s, start):
    """One submission as logged: seconds from round start, verdict, and how it ran."""
    return {"id": s["id"], "problem": key(s["problem"]), "at": s["creationTimeSeconds"] - start,
            "verdict": s.get("verdict", "TESTING"), "lang": s.get("programmingLanguage"),
            "testset": s.get("testset"), "passed": s.get("passedTestCount"),
            "ms": s.get("timeConsumedMillis"), "bytes": s.get("memoryConsumedBytes")}

def judge(rnd, subs):
    """-> solved keys, whether any submission is still testing, hardcore bust,
    per-problem stats and the round's submission log. Times in stats are seconds
    from the round start, except "time": the accept minute used for the penalty."""
    ids = {key(p) for p in rnd["problems"]}
    mine = sorted((s for s in subs if key(s["problem"]) in ids
                   and rnd["start"] <= s["creationTimeSeconds"] <= rnd["end"]),
                  key=lambda s: (s["creationTimeSeconds"], s["id"]))
    solved, pending, busted = set(), False, False
    stats = {k: {"wrong": 0, "time": None, "accept_s": None, "first_submit_s": None,
                 "attempts": 0, "compile_errors": 0, "verdicts": {}, "after_accept": 0,
                 "best_passed": None, "last_verdict": None} for k in ids}
    for s in mine:
        k, verdict, at = key(s["problem"]), s.get("verdict", "TESTING"), s["creationTimeSeconds"] - rnd["start"]
        st = stats[k]
        if verdict == "TESTING":
            pending = True
            continue
        if k in solved:
            st["after_accept"] += 1  # resubmits after the accept don't count
            continue
        st["attempts"] += 1
        st["last_verdict"] = verdict
        st["verdicts"][verdict] = st["verdicts"].get(verdict, 0) + 1
        if st["first_submit_s"] is None:
            st["first_submit_s"] = at
        if verdict != "OK" and s.get("passedTestCount") is not None:
            st["best_passed"] = max(st["best_passed"] or 0, s["passedTestCount"])
        if verdict == "OK":
            solved.add(k)
            st["time"], st["accept_s"] = at // 60, at
        elif verdict == "COMPILATION_ERROR":
            st["compile_errors"] += 1
        elif verdict not in NOT_PENALIZED:
            st["wrong"] += 1
            if rnd["hard"]:
                busted = True
                break
    # Time spent, assuming one problem at a time: from the previous accept (or the start)
    # to this accept. "debug_s" is from the first submission to the accept.
    prev = 0
    for order, k in enumerate(sorted(solved, key=lambda k: stats[k]["accept_s"]), 1):
        st = stats[k]
        st["solve_order"], st["spent_s"] = order, st["accept_s"] - prev
        st["debug_s"] = st["accept_s"] - st["first_submit_s"]
        prev = st["accept_s"]
    for st in stats.values():
        st["penalty"] = penalty(st)
    return solved, pending, busted, stats, [compact(s, rnd["start"]) for s in mine]

def penalty(st):
    """ICPC style: 20 per wrong answer plus the minute of the accept. Unsolved costs nothing."""
    return WRONG_PENALTY * st["wrong"] + st["time"] if st and st.get("time") is not None else 0

def total_penalty(rnd):
    return sum(penalty(st) for st in rnd.get("stats", {}).values())

# ---------- performance ----------
# Each problem is an Elo opponent rated at its Codeforces rating: someone rated r solves
# a problem rated r with probability 1/2. Solving faster than REFERENCE_MINUTES beats a
# stronger opponent: every halving of the time adds SPEED_POINTS, up to MAX_SPEED_POINTS,
# so blitzing an easy problem never turns it into a strong opponent.
SPEED_POINTS = 100    # rating points per doubling of speed; guess, tune on logged rounds
MAX_SPEED_POINTS = 300
REFERENCE_MINUTES = 30   # about what a contestant spends on a problem at their own rating
PRIOR_GAMES = 1       # imaginary draws against your current estimate; keeps 4/4 and 0/4 finite
UPDATE_SHARE = 0.25   # how far the estimate moves toward a round's performance
DEFAULT_RATING = 1400

def win_chance(rating, opponent):
    return 1 / (1 + 10 ** ((opponent - rating) / 400))

def opponents(rnd):
    """-> [(effective rating, won)] for each problem of a judged round."""
    out = []
    accepts = [st["accept_s"] for st in rnd["stats"].values() if st.get("accept_s") is not None]
    left = (rnd["end"] - rnd["start"] - max(accepts, default=0)) / 60  # after the last accept
    for p in rnd["problems"]:
        st = rnd["stats"].get(key(p), {})
        if st.get("accept_s") is not None:
            # time on this problem: since the previous accept, plus 20 minutes per wrong answer
            minutes, won = st["spent_s"] / 60 + WRONG_PENALTY * st["wrong"], True
        else:
            minutes, won = left, False  # failed in the time that was left for it
        boost = SPEED_POINTS * math.log2(REFERENCE_MINUTES / max(1, minutes))
        out.append((p["rating"] + max(-MAX_SPEED_POINTS, min(MAX_SPEED_POINTS, boost)), won))
    return out

def performance(rnd, prior):
    """The rating that best explains the round: expected wins equal actual wins.
    Expected wins only grow with the rating, so a bisection finds it."""
    games = opponents(rnd)
    target = sum(won for _, won in games) + PRIOR_GAMES / 2
    lo, hi = -1000.0, 6000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        expected = sum(win_chance(mid, r) for r, _ in games) + PRIOR_GAMES * win_chance(mid, prior)
        lo, hi = (mid, hi) if expected < target else (lo, mid)
    return round((lo + hi) / 2)

def replay_estimates(user):
    """Recomputes the rating estimate round by round, so changing a constant above
    updates every round. Starts from your Codeforces rating at the first round."""
    history = user.get("history", [])
    first = next((r.get("cf_rating") for r in history if r.get("cf_rating")), None)
    estimate = first or user.get("first_rating") or DEFAULT_RATING
    for r in history:
        if r.get("hard"):  # hardcore rounds don't count toward the rating
            for k in ("estimate_before", "performance", "estimate_after"):
                r.pop(k, None)
            continue
        if "stats" not in r:
            continue  # saved before submissions were logged: run --backfill
        r["estimate_before"] = round(estimate)
        r["performance"] = performance(r, estimate)
        estimate += UPDATE_SHARE * (r["performance"] - estimate)
        r["estimate_after"] = round(estimate)
    user["estimate"] = round(estimate)

def check(force=False):
    with lock:
        data = load()
        handle = data["handle"]
        user = current_user(data)
        rnd = user.get("round")
        if not rnd:
            return
        force = force or rnd.get("ending", False)
        solved, pending, busted, stats, log = judge(rnd, api(f"user.status?handle={handle}&from=1&count=100"))
        rnd["solved"], rnd["stats"], rnd["submissions"], rnd["ending"] = sorted(solved), stats, log, force
        over = force or time.time() >= rnd["end"] or len(solved) == 4 or busted
        if over and not pending:
            rnd["finished"] = int(time.time())
            rnd["ended_by"] = ("busted" if busted else "all solved" if len(solved) == 4
                               else "ended early" if force and time.time() < rnd["end"] else "time")
            rnd["penalty"] = total_penalty(rnd)
            old = user["level"]
            if not rnd["hard"]:  # hardcore rounds are for practice: level and rating stay put
                user["level"] = min(TOP, old + 1) if len(solved) == 4 else max(1, old - 1)
            missed = [p for p in rnd["problems"] if key(p) not in solved]
            user["history"].append({**rnd, "busted": busted, "to": user["level"]})
            replay_estimates(user)
            done = user["history"][-1]
            user["last"] = {"solved": len(solved), "from": old, "to": user["level"],
                            "busted": busted, "hard": rnd["hard"], "upsolve": missed[0] if missed else None,
                            "penalty": total_penalty(rnd), "performance": done.get("performance"),
                            "estimate_before": done.get("estimate_before"),
                            "estimate_after": done.get("estimate_after")}
            user["round"] = None
        save(data)

def refresh_upsolved():
    """Marks missed problems as upsolved once Codeforces shows an accepted submission for them."""
    with lock:
        data = load()
        user = current_user(data)
        if not user:
            return
        accepted = {}  # problem -> time of the first accept
        for s in api(f'user.status?handle={data["handle"]}'):
            if s.get("verdict") == "OK":
                k = key(s["problem"])
                accepted[k] = min(accepted.get(k, s["creationTimeSeconds"]), s["creationTimeSeconds"])
        now = int(time.time())
        done = user.setdefault("upsolved", {})
        for r in user.get("history", []):
            for p in r["problems"]:
                if key(p) not in r["solved"] and key(p) in accepted:
                    done.setdefault(key(p), accepted[key(p)])
        user["upsolve_checked"] = now
        save(data)

def url(p):
    return f'https://codeforces.com/contest/{p["contestId"]}/problem/{p["index"]}'

def name(p):
    return p.get("name") or f'{p["contestId"]}{p["index"]}'  # rounds saved before names were stored

def todo_list(user):
    """Missed problems still unsolved. Newest round first, easiest first within a round."""
    done, todo, upsolved, listed = user.get("upsolved", {}), [], 0, set()
    for r in reversed(user.get("history", [])):
        for p in sorted(r["problems"], key=lambda p: p["rating"]):
            k = key(p)
            if k in r["solved"] or k in listed:
                continue
            listed.add(k)
            if k in done:
                upsolved += 1
            else:
                todo.append({"url": url(p), "name": name(p), "rating": p["rating"],
                             "level": r["level"], "start": r["start"]})
    return todo, upsolved

def problem_stats(st):
    if not st:
        return {"wrong": None, "time": None, "penalty": None}
    return {"wrong": st["wrong"], "time": st["time"], "penalty": penalty(st)}

def view():
    """What the play page sees. Ratings and names of an open round are never sent."""
    data = load()
    user = current_user(data)
    rnd, last = user.get("round"), user.get("last")
    out = {"handle": data["handle"], "level": user.get("level"), "round": None,
           "estimate": user.get("estimate"),
           "last": None, "topics": TOPICS, "todo": len(todo_list(user)[0])}
    if rnd:
        out["round"] = {k: rnd[k] for k in ("level", "topic", "hard")}
        out["round"]["left"] = max(0, int(rnd["end"] - time.time()))
        stats = rnd.get("stats", {})
        out["round"]["problems"] = [{"url": url(p), "solved": key(p) in rnd["solved"],
                                     **problem_stats(stats.get(key(p)))}
                                    for p in rnd["problems"]]
        out["round"]["penalty"] = total_penalty(rnd)
    elif last:
        out["last"] = {**last, "upsolve": last["upsolve"] and url(last["upsolve"])}
    return out

def history_view():
    user = current_user(load())
    done = user.get("upsolved", {})
    rounds = []
    for r in reversed(user.get("history", [])):
        stats = r.get("stats")  # missing for rounds played before penalties were logged
        rounds.append({
            "start": r["start"], "minutes": round((r["end"] - r["start"]) / 60),
            "level": r["level"], "to": r.get("to"), "topic": r["topic"], "hard": r["hard"],
            "busted": r.get("busted", False), "solved": len(r["solved"]),
            "penalty": total_penalty(r) if stats else None,
            "performance": r.get("performance"), "estimate_before": r.get("estimate_before"),
            "estimate_after": r.get("estimate_after"),
            "problems": [{"url": url(p), "name": name(p), "rating": p["rating"],
                          "solved": key(p) in r["solved"], "upsolved": key(p) in done,
                          **problem_stats((stats or {}).get(key(p)))}
                         for p in r["problems"]]})
    return {"rounds": rounds}

def profile_view():
    data = load()
    user = current_user(data)
    everything = [r for r in user.get("history", []) if "stats" in r]
    history = [r for r in everything if not r.get("hard")]  # hardcore rounds aren't counted
    hard = [r for r in everything if r.get("hard")]
    done = user.get("upsolved", {})
    graph = ([{"t": history[0]["start"], "estimate": history[0]["estimate_before"], "performance": None}]
             if history else [])
    graph += [{"t": r["start"], "estimate": r["estimate_after"], "performance": r["performance"]}
              for r in history]
    by_tag, by_rating = {}, {}
    solved = tried = 0
    for r in history:
        for p in r["problems"]:
            ok, st = key(p) in r["solved"], r["stats"].get(key(p), {})
            solved, tried = solved + ok, tried + 1
            for t in p.get("tags", []):
                row = by_tag.setdefault(t, {"tag": t, "tried": 0, "solved": 0})
                row["tried"] += 1
                row["solved"] += ok
            row = by_rating.setdefault(p["rating"], {"rating": p["rating"], "tried": 0, "solved": 0, "minutes": []})
            row["tried"] += 1
            row["solved"] += ok
            if ok:
                row["minutes"].append(st["spent_s"] / 60)
    for row in by_rating.values():
        m = row.pop("minutes")
        row["avg_minutes"] = round(sum(m) / len(m)) if m else None
    best = max(history, key=lambda r: r["performance"], default=None)
    cf = next((r for r in reversed(history) if r.get("cf_rating")), {})
    return {
        "handle": data["handle"], "estimate": user.get("estimate"),
        "max_estimate": max((g["estimate"] for g in graph), default=None),
        "cf_rating": cf.get("cf_rating") or user.get("first_rating"), "cf_max_rating": cf.get("cf_max_rating"),
        "level": user.get("level"), "max_level": max((r["level"] for r in history if len(r["solved"]) == 4), default=None),
        "hardcore": len(hard), "hardcore_survived": sum(not r.get("busted") for r in hard),
        "rounds": len(history), "all_solved": sum(len(r["solved"]) == 4 for r in history),
        "solved": solved, "tried": tried, "upsolved": len(done),
        "avg_penalty": round(sum(r["penalty"] for r in history) / len(history)) if history else None,
        "avg_performance": round(sum(r["performance"] for r in history) / len(history)) if history else None,
        "best": best and {"performance": best["performance"], "t": best["start"]},
        "days": len({time.strftime("%Y-%m-%d", time.localtime(r["start"])) for r in history}),
        "graph": graph,
        "by_rating": sorted(by_rating.values(), key=lambda r: r["rating"]),
        "by_tag": sorted(by_tag.values(), key=lambda r: (-r["tried"], r["tag"]))}

def upsolve_view():
    user = current_user(load())
    todo, upsolved = todo_list(user)
    return {"todo": todo, "done": upsolved, "checked": user.get("upsolve_checked")}

class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json"):
        payload = body if isinstance(body, bytes) else json.dumps(body).encode()
        try:
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass  # the browser left (reload, closed tab) before we answered

    def local(self):  # blocks other websites from reaching this server by another name
        return self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")

    def do_GET(self):
        if not self.local():
            self.send(403, {})
        elif self.path == "/":
            self.send(200, PAGE.read_bytes(), "text/html")
        elif self.path == "/api/state":
            self.send(200, view())
        elif self.path == "/api/history":
            self.send(200, history_view())
        elif self.path == "/api/upsolve":
            self.send(200, upsolve_view())
        elif self.path == "/api/profile":
            self.send(200, profile_view())
        else:
            self.send(404, {})

    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type") != "application/json":
            return self.send(403, {})
        try:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if self.path == "/api/start":
                start(body)
            elif self.path == "/api/login":
                login(body)
            elif self.path == "/api/logout":
                logout()
            elif self.path in ("/api/check", "/api/end"):
                check(force=self.path == "/api/end")
            elif self.path == "/api/upsolve/refresh":
                refresh_upsolved()
                return self.send(200, upsolve_view())
            else:
                return self.send(404, {})
            self.send(200, view())
        except ValueError as e:
            self.send(400, {"error": str(e)})
        except Exception:
            traceback.print_exc()
            self.send(500, {"error": "Server error. The terminal has the details."})

    def log_message(self, *args):
        pass

class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        if isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)):
            return  # the browser hung up; nothing to report
        super().handle_error(request, client_address)

def backfill():
    """Adds the metadata and submission logs to rounds saved before they were collected.
    Keeps each round's recorded outcome (solved, level change); only adds detail."""
    with lock:
        data = load()
        handle, user = data["handle"], current_user(data)
        if not user:
            raise SystemExit("No rounds to backfill.")
        by_key = {key(p): p for p in problemset()}
        subs = api(f"user.status?handle={handle}")
        changes = api(f"user.rating?handle={handle}")
        rounds = user.get("history", []) + ([user["round"]] if user.get("round") else [])
        for r in rounds:
            r["problems"] = [{**problem_meta(by_key.get(key(p), p), i), **p}
                             for i, p in enumerate(r["problems"])]
            _, _, _, r["stats"], r["submissions"] = judge(r, subs)
            r.setdefault("minutes", (r["end"] - r["start"]) / 60)
            if "cf_rating" not in r:
                before = [c["newRating"] for c in changes if c["ratingUpdateTimeSeconds"] <= r["start"]]
                r["cf_rating"] = before[-1] if before else None
            if r is not user.get("round"):
                r.setdefault("penalty", total_penalty(r))
        replay_estimates(user)
        save(data)
        print(f"Backfilled {len(rounds)} rounds for {handle}.")

def watch():  # keeps judging even if the browser tab is closed
    while True:
        time.sleep(8)
        try:
            check()
        except Exception as e:
            print("Check failed:", e)

if __name__ == "__main__":
    if sys.argv[1:] == ["--backfill"]:  # run with the server stopped
        backfill()
        sys.exit()
    threading.Thread(target=watch, daemon=True).start()
    server = Server(("127.0.0.1", PORT), Handler)
    print(f"Open http://127.0.0.1:{PORT}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
