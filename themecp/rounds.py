"""Logging in, starting and judging rounds, and tracking upsolves."""
import random
import re
import time

from . import config, rating
from .cf import api, key, problem_meta, problemset
from .judge import judge, total_penalty
from .store import current_user, load, lock, save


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


def pick(pool, level, choice):
    """Four problems at the level's ratings, all sharing one topic unless choice is "none"."""
    topics = ([None] if choice == "none" else
              random.sample(config.TOPICS, len(config.TOPICS)) if choice == "random" else [choice])
    for topic in topics:
        picked = []
        for r in config.ratings(level):
            options = [p for p in pool if p.get("rating") == r and p not in picked
                       and (not topic or topic in p["tags"])]
            if not options:
                break
            picked.append(random.choice(options))
        if len(picked) == 4:
            return topic, picked
    raise ValueError("Not enough unseen problems. Try another topic or level.")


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
            level = config.level_for(info.get("rating", 1100))
        level = min(config.TOP, level)
        # Skip anything you've submitted to, and anything an earlier round already used.
        seen = {key(s["problem"]) for s in api(f"user.status?handle={handle}")}
        seen |= {key(p) for r in user.get("history", []) for p in r["problems"]}
        pool = [p for p in problemset()
                if p.get("contestId", 0) >= 1000 and "*special" not in p["tags"]
                and key(p) not in seen]
        choice = body.get("topic", "none")
        topic, picked = pick(pool, level, choice)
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


def check(force=False):
    """Judges the open round, and closes it when time is up, all four are solved,
    a hardcore round gets a wrong answer, or force (ending it early)."""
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
                user["level"] = min(config.TOP, old + 1) if len(solved) == 4 else max(1, old - 1)
            missed = [p for p in rnd["problems"] if key(p) not in solved]
            user["history"].append({**rnd, "busted": busted, "to": user["level"]})
            rating.replay_estimates(user)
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
        done = user.setdefault("upsolved", {})
        for r in user.get("history", []):
            for p in r["problems"]:
                if key(p) not in r["solved"] and key(p) in accepted:
                    done.setdefault(key(p), accepted[key(p)])
        user["upsolve_checked"] = int(time.time())
        save(data)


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
        rating.replay_estimates(user)
        save(data)
        print(f"Backfilled {len(rounds)} rounds for {handle}.")
