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
            return [{"handle": method.split("=")[1].capitalize(), "rating": 1500, "maxRating": 1600, "rank": "specialist"}]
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
        self.assertEqual(rounds.login({"handle": "tester"}), "Tester")  # Codeforces' spelling

    def test_a_full_round_moves_level_and_rating(self):
        rounds.start("Tester", {"level": 5, "minutes": 60, "topic": "none"})
        picked = store.open_round("Tester")["problems"]
        self.cf.submit(picked[0], "WRONG_ANSWER")
        for p in picked:
            self.cf.submit(p, "OK")
        rounds.check("Tester")
        self.assertIsNone(store.open_round("Tester"))
        last = views.play("Tester")["last"]
        self.assertEqual((last["solved"], last["from"], last["to"]), (4, 5, 6))
        self.assertEqual(last["penalty"], 20)  # one wrong answer, all accepted in minute 0
        self.assertGreater(last["estimate_after"], 1500)
        self.assertEqual(store.get_user("Tester")["level"], 6)
        self.assertEqual(views.profile("Tester")["max_level"], 5)

    def test_ending_early_drops_a_level(self):
        rounds.start("Tester", {"level": 5, "minutes": 60, "topic": "none"})
        rounds.check("Tester", force=True)
        rnd = store.finished_rounds("Tester")[0]
        self.assertEqual((rnd["ended_by"], rnd["to"]), ("ended early", 4))
        self.assertEqual(len(views.upsolve("Tester")["todo"]), 4)

    def test_hardcore_round_changes_nothing(self):
        rounds.start("Tester", {"level": 5, "minutes": 60, "topic": "none", "hard": True})
        self.cf.submit(store.open_round("Tester")["problems"][0], "WRONG_ANSWER")
        rounds.check("Tester")
        rnd = store.finished_rounds("Tester")[0]
        self.assertEqual((rnd["ended_by"], rnd["to"], rnd["performance"]), ("busted", 5, None))
        self.assertEqual(store.get_user("Tester")["level"], 5)
        self.assertEqual(views.profile("Tester")["hardcore"], 1)

    def test_a_second_round_skips_used_problems(self):
        rounds.start("Tester", {"level": 5, "minutes": 60, "topic": "none"})
        rounds.check("Tester", force=True)
        with self.assertRaises(ValueError):  # the fake has only one problem per rating
            rounds.start("Tester", {"level": 5, "minutes": 60, "topic": "none"})

    def test_two_people_play_at_the_same_time(self):
        rounds.login({"handle": "friend"})
        for who in ("Tester", "Friend"):
            rounds.start(who, {"level": 5, "minutes": 60, "topic": "none"})
        with self.assertRaises(ValueError):
            rounds.start("Tester", {"level": 5, "minutes": 60, "topic": "none"})
        self.assertEqual({p["handle"] for p in views.group("Tester")["playing"]}, {"Tester", "Friend"})
        rounds.check("Tester", force=True)
        self.assertIsNone(store.open_round("Tester"))
        self.assertIsNotNone(store.open_round("Friend"))
        self.assertEqual(views.history("Friend"), {"rounds": []})

    def test_a_round_left_open_is_scored_later_with_the_real_times(self):
        rounds.start("Tester", {"level": 5, "minutes": 60, "topic": "none"})
        rnd = store.open_round("Tester")
        with store.db() as c:  # as if it had been started two hours ago
            c.execute("UPDATE rounds SET start_time = start_time - 7200, end_time = end_time - 7200")
        for n, p in enumerate(rnd["problems"][:2]):
            self.cf.submit(p, "OK")
            self.cf.submissions[-1]["creationTimeSeconds"] = rnd["start"] - 7200 + 600 * (n + 1)
        self.cf.submit(rnd["problems"][2], "OK")  # after time was up
        rounds.check_overdue()
        done = store.finished_rounds("Tester")[0]
        self.assertEqual((len(done["solved"]), done["penalty"], done["ended_by"]), (2, 30, "time"))

    def test_group_page_compares_everyone(self):
        rounds.login({"handle": "friend"})
        rounds.login({"handle": "idle"})  # never played: not listed
        for who in ("Tester", "Friend"):
            rounds.start(who, {"level": 5, "minutes": 60, "topic": "none"})
            rounds.check(who, force=True)
        seen = views.group("Tester")
        self.assertEqual({m["handle"] for m in seen["members"]}, {"Tester", "Friend"})
        self.assertEqual([(t["tag"], t["tried"], t["weak"]) for t in seen["tags"]], [("dp", 8, True)])
        self.assertEqual(seen["missed"][0]["by"], ["Friend", "Tester"])  # the same problems for both
        self.assertEqual((len(seen["recent"]), seen["members"][0]["week"]), (2, 1))


if __name__ == "__main__":
    unittest.main()
