import tempfile
import unittest
from pathlib import Path

from themecp import config, store


class TempDB(unittest.TestCase):
    """Each test gets its own empty database."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_db, config.DB = config.DB, Path(self.tmp.name) / "test.db"
        store.init()

    def tearDown(self):
        config.DB = self.old_db
        self.tmp.cleanup()


def meta(contest, index, rating, slot, tags=("dp",)):
    return {"contestId": contest, "index": index, "name": f"P{contest}{index}", "rating": rating,
            "tags": list(tags), "slot": slot, "points": None, "type": "PROGRAMMING", "solved_by": 100,
            "contest_name": "Round", "contest_type": "CF", "contest_start": 1_600_000_000,
            "contest_minutes": 120}
