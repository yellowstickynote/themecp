#!/usr/bin/env python3
"""Rebuilds levels.csv from real Codeforces rounds, weighting recent rounds more.

  python analyze.py                  # half-life 2.5 years, writes levels.csv
  python analyze.py --halflife 1.5   # lean harder on recent rounds
  python analyze.py --since 2021     # ignore rounds before 2021
  python analyze.py --dry-run        # print the tables, change nothing

Needs internet access to codeforces.com. Uses two API calls.
"""
import argparse, csv, json, re, time, urllib.request
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
SECONDS_PER_YEAR = 365.25 * 86400
LETTERS = "ABCDEFGH"

def api(method):
    with urllib.request.urlopen("https://codeforces.com/api/" + method, timeout=120) as r:
        data = json.load(r)
    time.sleep(2)
    if data["status"] != "OK":
        raise SystemExit(data.get("comment", "Codeforces API error"))
    return data["result"]

def classify(name):
    """Returns the letter offset: Div. 2 style rounds start at A, Div. 1 starts at about Div. 2 C."""
    if re.search(r"div\.?\s*[34]\b|global|hello|good bye|happy new year", name, re.I):
        return None
    if re.search(r"div\.?\s*1\s*\+\s*div\.?\s*2", name, re.I) or "Educational" in name:
        return 0
    if re.search(r"div\.?\s*2", name, re.I):
        return 0
    if re.search(r"div\.?\s*1", name, re.I):
        return 2
    return None

def collect(contests, problems, since_year=None):
    """-> list of (position 0..7, rating, start time), one per distinct problem."""
    info = {c["id"]: (classify(c["name"]), c.get("startTimeSeconds")) for c in contests
            if c.get("phase") == "FINISHED"}
    # A Div. 1 round re-uses Div. 2 problems under another contest id. Count each once.
    div2_names = {p["name"] for p in problems if info.get(p.get("contestId"), (None,))[0] == 0}
    rows, seen = [], set()
    for p in problems:
        offset, start = info.get(p.get("contestId"), (None, None))
        if offset is None or not start or "rating" not in p or p["name"] in seen:
            continue
        if offset == 2 and p["name"] in div2_names:
            continue
        pos = LETTERS.find(p["index"][0]) + offset
        if not 0 <= pos < len(LETTERS):
            continue
        if since_year and time.gmtime(start).tm_year < since_year:
            continue
        seen.add(p["name"])
        rows.append((pos, p["rating"], start))
    return rows

def weighted_median(pairs):
    pairs = sorted(pairs)
    half, acc = sum(w for _, w in pairs) / 2, 0
    for value, w in pairs:
        acc += w
        if acc >= half:
            return value

def curve_from(rows, now, halflife, min_samples=30):
    by_pos = defaultdict(list)
    for pos, rating, start in rows:
        by_pos[pos].append((rating, 0.5 ** ((now - start) / SECONDS_PER_YEAR / halflife)))
    curve = []
    for pos in range(len(LETTERS)):
        if len(by_pos[pos]) < min_samples:
            break
        curve.append(weighted_median(by_pos[pos]))
    for i in range(1, len(curve)):
        curve[i] = max(curve[i], curve[i - 1])   # harder letters never get easier
    return curve, {p: len(v) for p, v in by_pos.items()}

def at(curve, x):
    """Rating at fractional position x. Extends past the last letter using its last gap, up to +300 each."""
    if x <= 0:
        return curve[0]
    top = len(curve) - 1
    if x >= top:
        gap = min(300, max(100, curve[-1] - curve[-2]))
        return curve[-1] + (x - top) * gap
    i = int(x)
    return curve[i] + (x - i) * (curve[i + 1] - curve[i])

def position_of(curve, rating):
    for _ in range(1):
        if rating <= curve[0]:
            return 0.0
        for i in range(len(curve) - 1):
            if curve[i] <= rating <= curve[i + 1] and curve[i + 1] > curve[i]:
                return i + (rating - curve[i]) / (curve[i + 1] - curve[i])
        gap = min(300, max(100, curve[-1] - curve[-2]))
        return len(curve) - 1 + (rating - curve[-1]) / gap

def build_levels(curve, performances):
    """The hardest problem sits at the level's performance. The others are one, two and three letters easier."""
    out, prev = [], [800] * 4
    for level, perf in performances:
        x = position_of(curve, perf)
        r = [at(curve, x - k) for k in (3, 2, 1, 0)]
        r = [min(3500, max(800, int(round(v / 100.0)) * 100)) for v in r]
        r = sorted(max(a, b) for a, b in zip(r, prev))   # never easier than the previous level
        out.append((level, perf, *r))
        prev = r
    return out

def default_performances():
    """Level -> performance, the same table as the shipped levels.csv (used when that file is missing)."""
    marks = [(1, 900), (5, 1100), (9, 1200), (13, 1400), (97, 3500), (101, 3700), (105, 3800), (109, 4000)]
    out = []
    for (l0, p0), (l1, p1) in zip(marks, marks[1:]):
        for lv in range(l0, l1):
            out.append((lv, p0 + (p1 - p0) * (lv - l0) // (l1 - l0)))
    return out + [marks[-1]]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--halflife", type=float, default=2.5, help="years until a round counts half as much")
    ap.add_argument("--since", type=int)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    contests, problems = api("contest.list"), api("problemset.problems")["problems"]
    now = time.time()
    rows = collect(contests, problems, a.since)
    curve, counts = curve_from(rows, now, a.halflife)
    if len(curve) < 4:
        raise SystemExit("Too few rated problems found to build a curve.")

    print("Weighted median rating by problem position (Div. 2 letters; Div. 1 shifted by two):")
    for i, v in enumerate(curve):
        print(f"  {LETTERS[i]}  {v:>5.0f}   ({counts[i]} problems)")
    print("\nDrift: median rating of each letter by year, unweighted")
    years = defaultdict(lambda: defaultdict(list))
    for pos, rating, start in rows:
        years[time.gmtime(start).tm_year][pos].append(rating)
    for y in sorted(years):
        cells = [f"{sorted(years[y][p])[len(years[y][p]) // 2]:>5}" if len(years[y][p]) >= 5 else "    -" for p in range(len(curve))]
        print(f"  {y}  " + " ".join(cells))

    path = HERE / "levels.csv"
    if path.exists():
        perfs = [(int(r["level"]), int(r["performance"])) for r in csv.DictReader(path.open())]
    else:
        perfs = default_performances()
    levels = build_levels(curve, perfs)
    for lv in (1, 13, 25, 37, 49, 61, 73, 85, 97, 109):
        print(*levels[lv - 1])
    if not a.dry_run:
        with path.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow("level performance p1 p2 p3 p4".split())
            w.writerows(levels)
        print("\nWrote", path)

if __name__ == "__main__":
    main()
