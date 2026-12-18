import unittest

from themecp.judge import judge, penalty, total_penalty

START = 1_000_000


def problem(index, rating=1000):
    return {"contestId": 1500, "index": index, "rating": rating}


def sub(minute, index, verdict, sid, second=0):
    return {"id": sid, "problem": {"contestId": 1500, "index": index},
            "creationTimeSeconds": START + minute * 60 + second, "verdict": verdict,
            "passedTestCount": 2}


def round_(hard=False):
    return {"start": START, "end": START + 3600, "hard": hard,
            "problems": [problem(i) for i in "ABCD"]}


class JudgeTest(unittest.TestCase):
    def test_wrong_answers_and_accept_time_make_the_penalty(self):
        solved, pending, busted, stats, log = judge(round_(), [
            sub(3, "A", "WRONG_ANSWER", 1), sub(8, "A", "OK", 2, second=30)])
        self.assertEqual(solved, {"1500A"})
        self.assertFalse(pending or busted)
        self.assertEqual(stats["1500A"]["wrong"], 1)
        self.assertEqual(stats["1500A"]["time"], 8)  # minute 8, seconds dropped
        self.assertEqual(penalty(stats["1500A"]), 28)
        self.assertEqual(len(log), 2)

    def test_compile_errors_and_skips_cost_nothing(self):
        _, _, _, stats, _ = judge(round_(), [
            sub(1, "B", "COMPILATION_ERROR", 1), sub(2, "B", "SKIPPED", 2), sub(5, "B", "OK", 3)])
        st = stats["1500B"]
        self.assertEqual((st["wrong"], st["compile_errors"], st["attempts"]), (0, 1, 3))
        self.assertEqual(penalty(st), 5)

    def test_submissions_after_the_accept_are_ignored(self):
        _, _, _, stats, _ = judge(round_(), [sub(5, "A", "OK", 1), sub(6, "A", "WRONG_ANSWER", 2)])
        self.assertEqual((stats["1500A"]["wrong"], stats["1500A"]["after_accept"]), (0, 1))

    def test_unsolved_problems_cost_nothing_but_keep_their_wrong_answers(self):
        _, _, _, stats, _ = judge(round_(), [sub(5, "C", "TIME_LIMIT_EXCEEDED", 1)])
        self.assertEqual(stats["1500C"]["wrong"], 1)
        self.assertEqual(penalty(stats["1500C"]), 0)

    def test_testing_submission_is_pending(self):
        _, pending, _, _, _ = judge(round_(), [sub(5, "A", "TESTING", 1)])
        self.assertTrue(pending)

    def test_submissions_outside_the_round_or_on_other_problems_are_ignored(self):
        early = sub(0, "A", "OK", 1)
        early["creationTimeSeconds"] = START - 1
        other = {**sub(5, "A", "OK", 2), "problem": {"contestId": 1, "index": "A"}}
        solved, _, _, _, log = judge(round_(), [early, other])
        self.assertEqual((solved, log), (set(), []))

    def test_hardcore_round_ends_on_the_first_wrong_answer(self):
        solved, _, busted, _, _ = judge(round_(hard=True), [
            sub(2, "A", "WRONG_ANSWER", 1), sub(5, "B", "OK", 2)])
        self.assertTrue(busted)
        self.assertEqual(solved, set())

    def test_time_spent_runs_from_the_previous_accept(self):
        _, _, _, stats, _ = judge(round_(), [
            sub(4, "A", "OK", 1), sub(7, "B", "WRONG_ANSWER", 2), sub(10, "B", "OK", 3)])
        a, b = stats["1500A"], stats["1500B"]
        self.assertEqual((a["solve_order"], a["spent_s"]), (1, 240))
        self.assertEqual((b["solve_order"], b["spent_s"], b["debug_s"]), (2, 360, 180))

    def test_total_penalty_adds_up_the_problems(self):
        rnd = round_()
        rnd["stats"] = judge(rnd, [sub(4, "A", "OK", 1), sub(7, "B", "WRONG_ANSWER", 2),
                                   sub(10, "B", "OK", 3)])[3]
        self.assertEqual(total_penalty(rnd), 4 + 30)


if __name__ == "__main__":
    unittest.main()
