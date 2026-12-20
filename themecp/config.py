"""Paths, the level table and other fixed settings."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "themecp.db"
ROADMAP = ROOT / "roadmap.json"  # optional; the Roadmap page is hidden without it
STATIC = ROOT / "static"
PORT = 8000

TOPICS = ["greedy", "dp", "math", "constructive algorithms", "data structures",
          "brute force", "binary search", "graphs", "dfs and similar", "trees",
          "number theory", "combinatorics", "two pointers", "bitmasks",
          "strings", "sortings", "implementation", "dsu", "games", "geometry"]

# Edit levels.csv to change the difficulty of any level.
with (ROOT / "levels.csv").open() as f:
    LEVELS = {int(r["level"]): r for r in csv.DictReader(f)}
TOP = max(LEVELS)


def ratings(level):
    """The four problem ratings of a level."""
    return [int(LEVELS[level][f"p{i}"]) for i in range(1, 5)]


def level_for(rating):
    """The highest level whose performance is at or below a Codeforces rating."""
    return max([n for n, r in LEVELS.items() if int(r["performance"]) <= rating], default=1)
