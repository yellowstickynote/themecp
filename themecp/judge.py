"""Turns a round's Codeforces submissions into results and ICPC-style penalties.
Pure functions: no network, no storage."""
from .cf import key

WRONG_PENALTY = 20  # minutes per wrong answer, as in ICPC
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
    """20 per wrong answer plus the minute of the accept. Unsolved costs nothing."""
    return WRONG_PENALTY * st["wrong"] + st["time"] if st and st.get("time") is not None else 0


def total_penalty(rnd):
    return sum(penalty(st) for st in rnd.get("stats", {}).values())
