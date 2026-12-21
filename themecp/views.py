"""The JSON each page reads."""
import time
from datetime import datetime

from . import config, rating, store
from .cf import key, url
from .judge import penalty, total_penalty


def todo_list(rounds, done):
    """Missed problems still unsolved. Newest round first, easiest first within a round."""
    todo, upsolved, listed = [], 0, set()
    for r in reversed(rounds):
        for p in sorted(r["problems"], key=lambda p: p["rating"]):
            k = key(p)
            if k in r["solved"] or k in listed:
                continue
            listed.add(k)
            if k in done:
                upsolved += 1
            else:
                todo.append({"url": url(p), "name": p["name"], "rating": p["rating"],
                             "level": r["level"], "start": r["start"]})
    return todo, upsolved


def problem_stats(st):
    if not st:
        return {"wrong": None, "time": None, "penalty": None}
    return {"wrong": st["wrong"], "time": st["time"], "penalty": penalty(st)}


def performance_parts(r):
    """What the performance is made of; None for rounds without one, such as hardcore."""
    return rating.breakdown(r, r["estimate_before"]) if r["performance"] is not None else None


def pace(r, p):
    """Minutes spent on a solved problem, and what is typical at your rating then."""
    if key(p) not in r["solved"] or r["estimate_before"] is None:
        return {"spent": None, "typical": None}
    typical = rating.typical_minutes(p["rating"], r["estimate_before"], (r["end"] - r["start"]) / 60)
    return {"spent": round(r["stats"][key(p)]["spent_s"] / 60), "typical": round(typical)}


def play(handle):
    """What the play page sees. Ratings and names of an open round are never sent."""
    out = {"handle": handle, "level": None, "estimate": None, "round": None, "last": None,
           "topics": config.TOPICS, "todo": 0, "roadmap": config.ROADMAP.exists()}
    if not handle:
        return out
    user, rnd = store.get_user(handle), store.open_round(handle)
    rounds = store.finished_rounds(handle)
    out.update(level=user["level"], estimate=user["estimate"],
               todo=len(todo_list(rounds, store.upsolved(handle))[0]))
    if rnd:
        stats = rnd.get("stats", {})
        out["round"] = {"level": rnd["level"], "topic": rnd["topic"], "hard": rnd["hard"],
                        "left": max(0, int(rnd["end"] - time.time())), "penalty": total_penalty(rnd),
                        "problems": [{"url": url(p), "solved": key(p) in rnd["solved"],
                                      **problem_stats(stats.get(key(p)))} for p in rnd["problems"]]}
    elif rounds:
        last = rounds[-1]
        out["last"] = {"solved": len(last["solved"]), "from": last["level"], "to": last["to"],
                       "busted": last["busted"], "hard": last["hard"], "penalty": last["penalty"],
                       "performance": last["performance"], "parts": performance_parts(last),
                       "estimate_before": last["estimate_before"], "estimate_after": last["estimate_after"]}
    return out


def history(handle):
    done = store.upsolved(handle)
    return {"rounds": [{
        "start": r["start"], "minutes": round((r["end"] - r["start"]) / 60),
        "level": r["level"], "to": r["to"], "topic": r["topic"], "hard": r["hard"],
        "busted": r["busted"], "solved": len(r["solved"]), "penalty": r["penalty"],
        "performance": r["performance"], "parts": performance_parts(r),
        "estimate_before": r["estimate_before"],
        "estimate_after": r["estimate_after"],
        "problems": [{"url": url(p), "name": p["name"], "rating": p["rating"],
                      "solved": key(p) in r["solved"], "upsolved": key(p) in done, **pace(r, p),
                      **problem_stats(r.get("stats", {}).get(key(p)))}
                     for p in r["problems"]]} for r in reversed(store.finished_rounds(handle))]}


def counted(rounds):
    """Rounds that count toward level, rating and statistics: all but the hardcore ones."""
    return [r for r in rounds if not r["hard"] and r["performance"] is not None]


def profile(handle):
    user, everything = store.get_user(handle), store.finished_rounds(handle)
    history = counted(everything)
    hard = [r for r in everything if r["hard"]]
    graph = ([{"t": history[0]["start"], "estimate": history[0]["estimate_before"], "performance": None}]
             if history else [])
    graph += [{"t": r["start"], "estimate": r["estimate_after"], "performance": r["performance"]}
              for r in history]
    by_tag, by_rating = {}, {}
    solved = tried = 0
    for r in history:
        for p in r["problems"]:
            ok, st = key(p) in r["solved"], r.get("stats", {}).get(key(p), {})
            solved, tried = solved + ok, tried + 1
            for t in p["tags"]:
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
    cf = next((r for r in reversed(history) if r["cf_rating"]), {})
    return {
        "handle": handle, "estimate": user["estimate"],
        "max_estimate": max((g["estimate"] for g in graph), default=None),
        "cf_rating": cf.get("cf_rating") or user["first_rating"], "cf_max_rating": cf.get("cf_max_rating"),
        "level": user["level"],
        "max_level": max((r["level"] for r in history if len(r["solved"]) == 4), default=None),
        "hardcore": len(hard), "hardcore_survived": sum(not r["busted"] for r in hard),
        "rounds": len(history), "all_solved": sum(len(r["solved"]) == 4 for r in history),
        "solved": solved, "tried": tried, "upsolved": len(store.upsolved(handle)),
        "avg_penalty": round(sum(r["penalty"] for r in history) / len(history)) if history else None,
        "avg_performance": round(sum(r["performance"] for r in history) / len(history)) if history else None,
        "best": best and {"performance": best["performance"], "t": best["start"]},
        "days": len({datetime.fromtimestamp(r["start"], config.TZ).date() for r in history}),
        "graph": graph,
        "by_rating": sorted(by_rating.values(), key=lambda r: r["rating"]),
        "by_tag": sorted(by_tag.values(), key=lambda r: (-r["tried"], r["tag"]))}


def upsolve(handle):
    todo, upsolved = todo_list(store.finished_rounds(handle), store.upsolved(handle))
    return {"todo": todo, "done": upsolved, "checked": store.get_user(handle)["upsolve_checked"]}


RECENT = 15       # rounds and problems listed on the group page
WEAK = 0.5        # a topic is weak when everyone who knows it solves less than this share
WEAK_TRIES = 2    # knowing it means having tried at least this many problems


def group(handle):
    """Everyone who has played, side by side."""
    now, members, recent, missed, tags = time.time(), [], [], {}, {}
    for name in store.handles():
        everything, user, done = store.finished_rounds(name), store.get_user(name), store.upsolved(name)
        if not everything and not store.open_round(name):
            continue
        history = counted(everything)
        problems = [(r, p, key(p) in r["solved"]) for r in history for p in r["problems"]]
        for r, p, ok in problems:
            for t in set(p["tags"]) & set(config.TOPICS):
                row = tags.setdefault(t, {}).setdefault(name, {"tried": 0, "solved": 0})
                row["tried"] += 1
                row["solved"] += ok
        for r in everything:
            for p in r["problems"]:
                if key(p) not in r["solved"] and key(p) not in done:
                    row = missed.setdefault(key(p), {"url": url(p), "name": p["name"], "rating": p["rating"],
                                                     "by": [], "at": 0})
                    row["by"] = sorted({*row["by"], name})
                    row["at"] = max(row["at"], r["start"])
        recent += [{"handle": name, "start": r["start"], "level": r["level"], "topic": r["topic"], "hard": r["hard"],
                    "busted": r["busted"], "solved": len(r["solved"]), "performance": r["performance"],
                    "estimate_before": r["estimate_before"], "estimate_after": r["estimate_after"]}
                   for r in everything]
        members.append({
            "handle": name, "estimate": user["estimate"], "level": user["level"], "rounds": len(history),
            "week": sum(r["start"] > now - 7 * 86400 for r in everything),
            "solved": sum(ok for *_, ok in problems), "tried": len(problems), "upsolved": len(done),
            "last": max((r["start"] for r in everything), default=None),
            "graph": ([{"t": history[0]["start"], "estimate": history[0]["estimate_before"]}] if history else [])
                     + [{"t": r["end"], "estimate": r["estimate_after"]} for r in history]})
    rows = []
    for t, by in tags.items():
        tried, solved = sum(v["tried"] for v in by.values()), sum(v["solved"] for v in by.values())
        known = [v for v in by.values() if v["tried"] >= WEAK_TRIES]
        rows.append({"tag": t, "by": by, "tried": tried, "solved": solved,
                     "weak": bool(known) and all(v["solved"] < WEAK * v["tried"] for v in known)})
    return {
        "members": sorted(members, key=lambda m: -(m["estimate"] or 0)),
        "playing": [{"handle": r["handle"], "level": r["level"], "topic": r["topic"], "hard": r["hard"],
                     "solved": len(r["solved"]), "left": int(r["end"] - now)}
                    for r in store.open_rounds() if r["end"] > now],
        "tags": sorted(rows, key=lambda r: (not r["weak"], -r["tried"], r["tag"])),
        "recent": sorted(recent, key=lambda r: -r["start"])[:RECENT],
        "missed": sorted(missed.values(), key=lambda p: (-len(p["by"]), -p["at"]))[:RECENT],
        "missed_total": len(missed)}
