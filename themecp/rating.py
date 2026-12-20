"""Estimates a rating from rounds. Pure functions: no network, no storage.

A round's performance has three parts:
  solves  each problem is an Elo opponent at its Codeforces rating; this is the rating
          that best explains which ones you solved
  speed   a bonus for solving faster than contestants of your rating typically do, or a
          malus for slower. Twice as fast (or slow) counts in full, beyond that no more
  wrongs  the same for wrong answers: fewer than typical adds, more subtracts
Speed and wrongs count most on problems that are an even match for you, and hardly at
all on ones far below you. Both average out to about zero for a typical contestant.

The numbers were measured in December 2026 on 42,500 results from 17 rated Codeforces
rounds: problems A to D, cut to the first hour, against the rating change Codeforces gave.
"""
import math

from .cf import key

SPEED_POINTS = 100       # for solving an even match twice as fast as typical
WRONG_POINTS = 40        # per wrong answer more or fewer than typical, on an even match
MAX_WRONG = 8            # wrong answers beyond this don't count further
PRIOR_GAMES = 2          # imaginary draws against your current estimate; keeps 4/4 and 0/4 finite
UPDATE_SHARE = 0.25      # how far the estimate moves toward a performance; Codeforces: about 0.24
DEFAULT_RATING = 1400


def win_chance(rating, opponent):
    return 1 / (1 + 10 ** ((opponent - rating) / 400))


def typical_minutes(problem, rating, round_minutes):
    """Median time contestants of this rating spend on a problem they do solve."""
    minutes = (32.4 * 2 ** ((0.268 * (problem - 1500) - 0.166 * (rating - 1500)) / 100)
               * (round_minutes / 60) ** 0.165)
    return min(max(1, minutes), round_minutes * 2 / 3)  # the fit means nothing far outside its data


def typical_wrongs(problem):
    """Mean wrong answers before the accept; hardly depends on the contestant."""
    return max(0, 0.38 + 0.035 * (problem - 1500) / 100)


def solve_rating(rnd, prior):
    """The rating whose expected solves equal the actual ones, with the imaginary draws.
    Expected solves only grow with the rating, so a bisection finds it."""
    solved = sum(st.get("accept_s") is not None for st in rnd["stats"].values())
    target = solved + PRIOR_GAMES / 2
    lo, hi = -1000.0, 6000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        expected = (sum(win_chance(mid, p["rating"]) for p in rnd["problems"])
                    + PRIOR_GAMES * win_chance(mid, prior))
        lo, hi = (mid, hi) if expected < target else (lo, mid)
    return (lo + hi) / 2


def breakdown(rnd, prior):
    """-> {"solves", "speed", "wrongs"}: whole points that add up to the performance."""
    round_minutes = (rnd["end"] - rnd["start"]) / 60
    speed = wrongs = 0
    for p in rnd["problems"]:
        st = rnd["stats"].get(key(p), {})
        if st.get("accept_s") is None:
            continue  # already counted as a loss
        chance = win_chance(prior, p["rating"])
        match = 4 * chance * (1 - chance)  # 1 for an even match, near 0 for a foregone one
        minutes = max(1, st["spent_s"] / 60)
        doublings = math.log2(typical_minutes(p["rating"], prior, round_minutes) / minutes)
        speed += SPEED_POINTS * match * max(-1, min(1, doublings))
        wrongs += WRONG_POINTS * match * (typical_wrongs(p["rating"]) - min(st["wrong"], MAX_WRONG))
    return {"solves": round(solve_rating(rnd, prior)), "speed": round(speed), "wrongs": round(wrongs)}


def performance(rnd, prior):
    return sum(breakdown(rnd, prior).values())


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
            continue  # never judged
        r["estimate_before"] = round(estimate)
        r["performance"] = performance(r, r["estimate_before"])
        estimate += UPDATE_SHARE * (r["performance"] - estimate)
        r["estimate_after"] = round(estimate)
    user["estimate"] = round(estimate)
