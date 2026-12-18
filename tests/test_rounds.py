"""A whole round, from login to result, with Codeforces replaced by canned answers."""
import time
import unittest
from unittest import mock

from themecp import config, rounds, store, views
from tests.helpers import TempDB, meta


class FakeCodeforces:
    def __init__(self):
        self.submissions = []
        level = config.ratings(5)
        self.problems = [{"contestId": 1500 + n, "index": "A", "name": f"P{n}", "rating": r, "tags": ["dp"]}
                         for n, r in enumerate(level)]

    def api(self, method):
        if method.startswith("user.info"):
            return [{"handle": "Tester", "rating": 1500, "maxRating": 1600, "rank": "specialist"}]
        if method.startswith("user.status"):
            return self.submissions
        raise AssertionError(method)

    def submit(self, problem, verdict):
        self.submissions.append({"id": len(self.submissions) + 1, "verdict": verdict,
                                 "problem": {"contestId": problem["contestId"], "index": problem["index"]},
                                 "creationTimeSeconds": int(time.time())})


class RoundTest(TempDB):
    def setUp(self):
        super().setUp()
        self.cf = FakeCodeforces()
        for target, fake in [("api", self.cf.api), ("problemset", lambda: self.cf.problems),
                             ("problem_meta", lambda p, i: meta(p["contestId"], "A", p["rating"], "ABCD"[i]))]:
            patcher = mock.patch.object(rounds, target, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        rounds.login({"handle": "tester"})

    def test_login_uses_the_codeforces_spelling(self):
        self.assertEqual(store.session_handle(), "Tester")
        with self.assertRaises(ValueError):
            rounds.login({"handle": "other"})

    def test_a_full_round_moves_level_and_rating(self):
        rounds.start({"level": 5, "minutes": 60, "topic": "none"})
        with self.assertRaises(ValueError):
            rounds.logout()  # not while a round is open
        picked = store.open_round()["problems"]
        self.cf.submit(picked[0], "WRONG_ANSWER")
        for p in picked:
            self.cf.submit(p, "OK")
        rounds.check()
        self.assertIsNone(store.open_round())
        last = views.play()["last"]
        self.assertEqual((last["solved"], last["from"], last["to"]), (4, 5, 6))
        self.assertEqual(last["penalty"], 20)  # one wrong answer, all accepted in minute 0
        self.assertGreater(last["estimate_after"], 1500)
        self.assertEqual(store.get_user("Tester")["level"], 6)
        self.assertEqual(views.profile()["max_level"], 5)

    def test_ending_early_drops_a_level(self):
        rounds.start({"level": 5, "minutes": 60, "topic": "none"})
        rounds.check(force=True)
        rnd = store.finished_rounds("Tester")[0]
        self.assertEqual((rnd["ended_by"], rnd["to"]), ("ended early", 4))
        self.assertEqual(len(views.upsolve()["todo"]), 4)

    def test_hardcore_round_changes_nothing(self):
        rounds.start({"level": 5, "minutes": 60, "topic": "none", "hard": True})
        self.cf.submit(store.open_round()["problems"][0], "WRONG_ANSWER")
        rounds.check()
        rnd = store.finished_rounds("Tester")[0]
        self.assertEqual((rnd["ended_by"], rnd["to"], rnd["performance"]), ("busted", 5, None))
        self.assertEqual(store.get_user("Tester")["level"], 5)
        self.assertEqual(views.profile()["hardcore"], 1)

    def test_a_second_round_skips_used_problems(self):
        rounds.start({"level": 5, "minutes": 60, "topic": "none"})
        rounds.check(force=True)
        with self.assertRaises(ValueError):  # the fake has only one problem per rating
            rounds.start({"level": 5, "minutes": 60, "topic": "none"})


if __name__ == "__main__":
    unittest.main()
