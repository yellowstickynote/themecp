#!/usr/bin/env python3
"""Run:  python server.py   then open http://127.0.0.1:8000"""
from urllib.parse import parse_qs, urlparse
import csv, json, os, random, re, sys, threading, time, traceback, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).parent
DATA, PAGE, PORT = HERE / "data.json", HERE / "static" / "index.html", 8000
TOPICS = ["greedy", "dp", "math", "constructive algorithms", "data structures",
          "brute force", "binary search", "graphs", "dfs and similar", "trees",
          "number theory", "combinatorics", "two pointers", "bitmasks",
          "strings", "sortings", "implementation", "dsu", "games", "geometry"]
lock, api_lock = threading.RLock(), threading.Lock()
_problemset = {"at": 0, "problems": []}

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
    """The full problem list is big and rarely changes, so keep it for an hour."""
    if time.time() - _problemset["at"] > 3600:
        _problemset["problems"] = api("problemset.problems")["problems"]
        _problemset["at"] = time.time()
    return _problemset["problems"]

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
    handle = str(body.get("handle", "")).strip()
    if not re.fullmatch(r"[\w.-]{1,24}", handle):
        raise ValueError("Enter a valid handle.")
    mins = float(body.get("minutes") or 60)
    if not 0 < mins <= 600:
        raise ValueError("Time must be between 1 and 600 minutes.")
    with lock:
        data = load()
        if any(u.get("round") for u in data["users"].values()):
            raise ValueError("A round is already open.")
        user = data["users"].setdefault(handle.lower(), {"level": None, "history": []})
        level = int(body.get("level") or user["level"] or 0)
        if level < 1:
            rating = api(f"user.info?handles={handle}")[0].get("rating", 1100)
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
            "problems": [{k: p[k] for k in ("contestId", "index", "rating", "name")} for p in picked]}
        data["handle"] = handle
        save(data)

def judge(rnd, subs):
    ids = {key(p) for p in rnd["problems"]}
    mine = sorted((s for s in subs if key(s["problem"]) in ids
                   and rnd["start"] <= s["creationTimeSeconds"] <= rnd["end"]),
                  key=lambda s: (s["creationTimeSeconds"], s["id"]))
    solved, pending, busted = set(), False, False
    for s in mine:
        verdict = s.get("verdict", "TESTING")
        if verdict == "TESTING":
            pending = True
        elif verdict == "OK":
            solved.add(key(s["problem"]))
        elif rnd["hard"] and verdict != "SKIPPED":
            busted = True
            break
    return solved, pending, busted

def check(force=False):
    with lock:
        data = load()
        handle = data["handle"]
        user = current_user(data)
        rnd = user.get("round")
        if not rnd:
            return
        force = force or rnd.get("ending", False)
        solved, pending, busted = judge(rnd, api(f"user.status?handle={handle}&from=1&count=100"))
        rnd["solved"], rnd["ending"] = sorted(solved), force
        over = force or time.time() >= rnd["end"] or len(solved) == 4 or busted
        if over and not pending:
            old = user["level"]
            user["level"] = min(TOP, old + 1) if len(solved) == 4 else max(1, old - 1)
            missed = [p for p in rnd["problems"] if key(p) not in solved]
            user["last"] = {"solved": len(solved), "from": old, "to": user["level"],
                            "busted": busted, "upsolve": missed[0] if missed else None}
            user["history"].append({**rnd, "busted": busted, "to": user["level"]})
            user["round"] = None
        save(data)

def refresh_upsolved():
    """Marks missed problems as upsolved once Codeforces shows an accepted submission for them."""
    with lock:
        data = load()
        user = current_user(data)
        if not user:
            return
        accepted = {key(s["problem"]) for s in api(f'user.status?handle={data["handle"]}')
                    if s.get("verdict") == "OK"}
        now = int(time.time())
        done = user.setdefault("upsolved", {})
        for r in user.get("history", []):
            for p in r["problems"]:
                if key(p) not in r["solved"] and key(p) in accepted:
                    done.setdefault(key(p), now)
        user["upsolve_checked"] = now
        save(data)

def url(p):
    return f'https://codeforces.com/problemset/problem/{p["contestId"]}/{p["index"]}'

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

def view():
    """What the play page sees. Ratings and names of an open round are never sent."""
    data = load()
    user = current_user(data)
    rnd, last = user.get("round"), user.get("last")
    out = {"handle": data["handle"], "level": user.get("level"), "round": None,
           "last": None, "topics": TOPICS, "todo": len(todo_list(user)[0])}
    if rnd:
        out["round"] = {k: rnd[k] for k in ("level", "topic", "hard")}
        out["round"]["left"] = max(0, int(rnd["end"] - time.time()))
        out["round"]["problems"] = [{"url": url(p), "solved": key(p) in rnd["solved"]}
                                    for p in rnd["problems"]]
    elif last:
        out["last"] = {**last, "upsolve": last["upsolve"] and url(last["upsolve"])}
    return out

def history_view():
    user = current_user(load())
    done = user.get("upsolved", {})
    rounds = []
    for r in reversed(user.get("history", [])):
        rounds.append({
            "start": r["start"], "minutes": round((r["end"] - r["start"]) / 60),
            "level": r["level"], "to": r.get("to"), "topic": r["topic"], "hard": r["hard"],
            "busted": r.get("busted", False), "solved": len(r["solved"]),
            "problems": [{"url": url(p), "name": name(p), "rating": p["rating"],
                          "solved": key(p) in r["solved"], "upsolved": key(p) in done}
                         for p in r["problems"]]})
    return {"rounds": rounds}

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
        elif self.path.startswith("/api/level?"):  # saved level for any handle
            handle = parse_qs(urlparse(self.path).query).get("handle", [""])[0].strip().lower()
            self.send(200, {"level": load()["users"].get(handle, {}).get("level")})
        else:
            self.send(404, {})

    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type") != "application/json":
            return self.send(403, {})
        try:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if self.path == "/api/start":
                start(body)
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

def watch():  # keeps judging even if the browser tab is closed
    while True:
        time.sleep(8)
        try:
            check()
        except Exception as e:
            print("Check failed:", e)

if __name__ == "__main__":
    threading.Thread(target=watch, daemon=True).start()
    server = Server(("127.0.0.1", PORT), Handler)
    print(f"Open http://127.0.0.1:{PORT}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
