"""Estimates a rating from rounds. Pure functions: no network, no storage.

Each problem is an Elo opponent rated at its Codeforces rating: someone rated r solves
a problem rated r with probability 1/2. Solving faster than REFERENCE_MINUTES beats a
stronger opponent: every halving of the time adds SPEED_POINTS, up to MAX_SPEED_POINTS,
so blitzing an easy problem never turns it into a strong opponent.
"""
import math

from .cf import key
from .judge import WRONG_PENALTY

SPEED_POINTS = 100       # rating points per doubling of speed; guess, tune on logged rounds
MAX_SPEED_POINTS = 300
REFERENCE_MINUTES = 30   # about what a contestant spends on a problem at their own rating
PRIOR_GAMES = 1          # imaginary draws against your current estimate; keeps 4/4 and 0/4 finite
UPDATE_SHARE = 0.25      # how far the estimate moves toward a round's performance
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
            continue  # saved before submissions were logged
        r["estimate_before"] = round(estimate)
        r["performance"] = performance(r, estimate)
        estimate += UPDATE_SHARE * (r["performance"] - estimate)
        r["estimate_after"] = round(estimate)
    user["estimate"] = round(estimate)
