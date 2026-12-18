"""The JSON each page reads."""
import time

from . import config
from .cf import key, url
from .judge import penalty, total_penalty
from .store import current_user, load


def name(p):
    return p.get("name") or key(p)  # rounds saved before names were stored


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


def play():
    """What the play page sees. Ratings and names of an open round are never sent."""
    data = load()
    user = current_user(data)
    rnd, last = user.get("round"), user.get("last")
    out = {"handle": data["handle"], "level": user.get("level"), "round": None,
           "estimate": user.get("estimate"),
           "last": None, "topics": config.TOPICS, "todo": len(todo_list(user)[0])}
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


def history():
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


def profile():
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
        "level": user.get("level"),
        "max_level": max((r["level"] for r in history if len(r["solved"]) == 4), default=None),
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


def upsolve():
    user = current_user(load())
    todo, upsolved = todo_list(user)
    return {"todo": todo, "done": upsolved, "checked": user.get("upsolve_checked")}
