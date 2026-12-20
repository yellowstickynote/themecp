"""The JSON each page reads."""
import time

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


def play():
    """What the play page sees. Ratings and names of an open round are never sent."""
    handle = store.session_handle()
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


def history():
    handle = store.session_handle()
    if not handle:
        return {"rounds": []}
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


def profile():
    handle = store.session_handle()
    if not handle:
        return {}
    user, everything = store.get_user(handle), store.finished_rounds(handle)
    history = [r for r in everything if not r["hard"]]  # hardcore rounds aren't counted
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
        "days": len({time.strftime("%Y-%m-%d", time.localtime(r["start"])) for r in history}),
        "graph": graph,
        "by_rating": sorted(by_rating.values(), key=lambda r: r["rating"]),
        "by_tag": sorted(by_tag.values(), key=lambda r: (-r["tried"], r["tag"]))}


def upsolve():
    handle = store.session_handle()
    if not handle:
        return {"todo": [], "done": 0, "checked": None}
    todo, upsolved = todo_list(store.finished_rounds(handle), store.upsolved(handle))
    return {"todo": todo, "done": upsolved, "checked": store.get_user(handle)["upsolve_checked"]}
