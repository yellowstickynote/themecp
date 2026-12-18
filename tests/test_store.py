import unittest

from themecp import store
from themecp.judge import judge
from tests.helpers import TempDB, meta

START = 1_000_000


class StoreTest(TempDB):
    def new_round(self, **extra):
        store.add_user("Tester", 1500)
        rnd = {"handle": "Tester", "level": 5, "topic": "dp", "hard": False, "start": START,
               "end": START + 3600, "minutes": 60, "topic_choice": "dp", "level_source": "typed",
               "cf_rating": 1500, "problems": [meta(1500, i, 1000 + 100 * n, i, ["dp", "greedy"])
                                               for n, i in enumerate("ABCD")], **extra}
        store.save_round(rnd)
        return rnd

    def test_a_round_comes_back_as_it_was_saved(self):
        rnd = self.new_round()
        subs = [{"id": 7, "problem": {"contestId": 1500, "index": "A"}, "creationTimeSeconds": START + 300,
                 "verdict": "WRONG_ANSWER", "passedTestCount": 3},
                {"id": 8, "problem": {"contestId": 1500, "index": "A"}, "creationTimeSeconds": START + 600,
                 "verdict": "OK"}]
        solved, _, _, rnd["stats"], rnd["submissions"] = judge(rnd, subs)
        rnd["solved"] = sorted(solved)
        store.save_round(rnd)
        back = store.open_round("tester")  # handles ignore case
        self.assertEqual(back["problems"], rnd["problems"])
        self.assertEqual(back["solved"], ["1500A"])
        self.assertEqual(back["stats"]["1500A"]["penalty"], 30)
        self.assertEqual(back["stats"]["1500A"]["verdicts"], {"WRONG_ANSWER": 1, "OK": 1})
        self.assertEqual([s["id"] for s in back["submissions"]], [7, 8])
        self.assertEqual(store.used_problems("Tester"), {"1500A", "1500B", "1500C", "1500D"})

    def test_unjudged_round_has_no_stats(self):
        self.new_round()
        self.assertNotIn("stats", store.open_round())

    def test_finished_rounds_leave_the_open_slot(self):
        rnd = self.new_round()
        rnd.update(finished=START + 3600, to=4, penalty=0)
        store.save_round(rnd)
        self.assertIsNone(store.open_round())
        self.assertEqual([r["to"] for r in store.finished_rounds("Tester")], [4])

    def test_session_and_users(self):
        self.assertTrue(store.empty())
        self.assertEqual(store.add_user("Tester", 1500), "Tester")
        self.assertEqual(store.add_user("TESTER", 1700), "Tester")  # keeps the first spelling
        store.set_session("Tester")
        self.assertEqual(store.session_handle(), "Tester")
        store.update_user("Tester", level=7)
        self.assertEqual(store.get_user("tester")["level"], 7)
        store.set_session(None)
        self.assertIsNone(store.session_handle())

    def test_upsolves_keep_their_first_time(self):
        self.new_round()
        store.add_upsolves("Tester", [(1500, "A", 100)])
        store.add_upsolves("Tester", [(1500, "A", 200), (1500, "B", 300)])
        self.assertEqual(store.upsolved("Tester"), {"1500A": 100, "1500B": 300})


if __name__ == "__main__":
    unittest.main()
