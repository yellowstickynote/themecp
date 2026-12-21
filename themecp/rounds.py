"""Logging in, starting and judging rounds, and tracking upsolves."""
import random
import re
import sqlite3
import time

from . import config, rating, store
from .cf import api, key, problem_meta, problemset
from .judge import judge, total_penalty


def login(body):
    """Adds the user if new. Returns the handle in Codeforces' own spelling."""
    handle = str(body.get("handle", "")).strip()
    if not re.fullmatch(r"[\w.-]{1,24}", handle):
        raise ValueError("Enter a valid handle.")
    user = store.get_user(handle)
    if user:
        return user["handle"]
    info = api(f"user.info?handles={handle}")[0]  # fails if Codeforces has no such user
    return store.add_user(info["handle"], info.get("rating"))  # the rating starts the estimate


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


def start(handle, body):
    mins = float(body.get("minutes") or 60)
    if not 0 < mins <= 600:
        raise ValueError("Time must be between 1 and 600 minutes.")
    if store.open_round(handle):
        raise ValueError("A round is already open.")
    user = store.get_user(handle)
    info = api(f"user.info?handles={handle}")[0]
    level = int(body.get("level") or user["level"] or 0)
    source = "typed" if body.get("level") else "saved" if level else "rating"
    if level < 1:
        level = config.level_for(info.get("rating", 1100))
    level = min(config.TOP, level)
    # Skip anything you've submitted to, and anything an earlier round already used.
    seen = {key(s["problem"]) for s in api(f"user.status?handle={handle}")}
    seen |= store.used_problems(handle)
    pool = [p for p in problemset()
            if p.get("contestId", 0) >= 1000 and "*special" not in p["tags"]
            and key(p) not in seen]
    choice = body.get("topic", "none")
    topic, picked = pick(pool, level, choice)
    now = int(time.time())
    try:
        store.save_round({
            "handle": handle, "level": level, "topic": topic, "hard": bool(body.get("hard")),
            "start": now, "end": now + round(mins * 60), "minutes": mins,
            "topic_choice": choice, "level_source": source,
            "cf_rating": info.get("rating"), "cf_max_rating": info.get("maxRating"),
            "cf_rank": info.get("rank"),
            "problems": [problem_meta(p, i) for i, p in enumerate(picked)]})
    except sqlite3.IntegrityError:  # another tab was faster
        raise ValueError("A round is already open.")
    store.update_user(handle, level=level)


def submissions_since(handle, start):
    """The latest submissions, going back at least to start."""
    subs = api(f"user.status?handle={handle}&from=1&count=100")
    if len(subs) == 100 and subs[-1]["creationTimeSeconds"] >= start:  # checked long after the round
        subs = api(f"user.status?handle={handle}")
    return subs


def check(handle, force=False):
    """Judges the user's open round, and closes it when time is up, all four are solved,
    a hardcore round gets a wrong answer, or force (ending it early).
    Nothing runs in between: Codeforces keeps the submission times, so checking late is as good."""
    rnd = store.open_round(handle)
    if not rnd:
        return
    force = force or rnd["ending"]
    solved, pending, busted, stats, log = judge(rnd, submissions_since(handle, rnd["start"]))
    rnd.update(solved=sorted(solved), stats=stats, submissions=log, ending=force)
    if (force or time.time() >= rnd["end"] or len(solved) == 4 or busted) and not pending:
        close(rnd, busted)
    if store.save_round(rnd) and rnd.get("finished"):
        replay(handle)


def check_overdue():
    """Closes everyone's rounds whose time is up, for people who left the page before the end."""
    for rnd in store.open_rounds():
        if time.time() >= rnd["end"]:
            check(rnd["handle"])


def close(rnd, busted):
    rnd["finished"] = int(time.time())
    rnd["busted"] = busted
    rnd["ended_by"] = ("busted" if busted else "all solved" if len(rnd["solved"]) == 4
                       else "ended early" if rnd["ending"] and rnd["finished"] < rnd["end"] else "time")
    rnd["penalty"] = total_penalty(rnd)
    rnd["to"] = rnd["level"]
    if not rnd["hard"]:  # hardcore rounds are for practice: level and rating stay put
        up = len(rnd["solved"]) == 4
        rnd["to"] = min(config.TOP, rnd["level"] + 1) if up else max(1, rnd["level"] - 1)


def replay(handle):
    """Recomputes a user's rating estimates; run after a round or after tuning rating.py."""
    user = {"history": store.finished_rounds(handle),
            "first_rating": store.get_user(handle)["first_rating"]}
    rating.replay_estimates(user)
    store.save_estimates(handle, user["history"], user["estimate"])


def refresh_upsolved(handle):
    """Marks missed problems as upsolved once Codeforces shows an accepted submission for them."""
    accepted = {}  # problem -> time of the first accept
    for s in api(f"user.status?handle={handle}"):
        if s.get("verdict") == "OK":
            k = key(s["problem"])
            accepted[k] = min(accepted.get(k, s["creationTimeSeconds"]), s["creationTimeSeconds"])
    store.add_upsolves(handle, [(p["contestId"], p["index"], accepted[key(p)])
                                for r in store.finished_rounds(handle) for p in r["problems"]
                                if key(p) not in r["solved"] and key(p) in accepted])
    store.update_user(handle, upsolve_checked=int(time.time()))
