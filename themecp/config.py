"""Paths, the level table and other fixed settings."""
import csv
import os
from datetime import timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if (ROOT / ".env").exists():  # settings that must not be in git; real environment variables win
    for line in (ROOT / ".env").read_text().splitlines():
        name, eq, value = line.partition("=")
        if eq and not name.lstrip().startswith("#"):
            os.environ.setdefault(name.strip(), value.strip().strip("\"'"))
TURSO_URL = os.environ.get("TURSO_URL", "")
TURSO_TOKEN = os.environ.get("TURSO_TOKEN", "")
TEST_DB = None  # the tests put a throwaway SQLite file here, so they never reach Turso

ROADMAP = ROOT / "roadmap.json"  # optional; the Roadmap page is hidden without it
STATIC = ROOT / "static"
PORT = 8000
TZ = timezone(timedelta(hours=1))  # Tunisia: decides which day it is for the roadmap and "days played"
HOSTED = bool(os.environ.get("VERCEL"))  # running on Vercel rather than on your own computer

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
