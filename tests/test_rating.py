import unittest

from themecp import rating
from themecp.judge import judge

START = 1_000_000


def played(ratings, solves, minutes=60, hard=False):
    """A judged round; solves maps slot index -> (accept minute, wrong answers)."""
    rnd = {"start": START, "end": START + minutes * 60, "hard": hard,
           "problems": [{"contestId": 1500, "index": "ABCD"[i], "rating": r} for i, r in enumerate(ratings)]}
    subs, sid = [], 0
    for i, (minute, wrong) in solves.items():
        for _ in range(wrong):
            sid += 1
            subs.append({"id": sid, "problem": {"contestId": 1500, "index": "ABCD"[i]},
                         "creationTimeSeconds": START + minute * 60 - 30, "verdict": "WRONG_ANSWER"})
        sid += 1
        subs.append({"id": sid, "problem": {"contestId": 1500, "index": "ABCD"[i]},
                     "creationTimeSeconds": START + minute * 60, "verdict": "OK"})
    solved, _, _, rnd["stats"], _ = judge(rnd, subs)
    rnd["solved"] = sorted(solved)
    return rnd


class RatingTest(unittest.TestCase):
    def test_equal_ratings_are_a_coin_flip(self):
        self.assertAlmostEqual(rating.win_chance(1500, 1500), 0.5)
        self.assertAlmostEqual(rating.win_chance(1900, 1500), 10 / 11)

    def test_failing_the_problem_at_your_rating_lands_below_it(self):
        # the case that exposed the first, too generous speed bonus
        rnd = played([800, 900, 1300, 1600], {0: (2, 0), 1: (8, 0), 2: (28, 0)})
        self.assertLess(rating.performance(rnd, 1644), 1644)

    def test_solving_everything_or_nothing_stays_finite(self):
        ratings = [1200, 1400, 1600, 1800]
        best = rating.performance(played(ratings, {0: (5, 0), 1: (15, 0), 2: (30, 0), 3: (50, 0)}), 1600)
        worst = rating.performance(played(ratings, {}), 1600)
        self.assertLess(worst, 1600)
        self.assertGreater(best, 1600)
        self.assertLess(best, 2600)
        self.assertGreater(worst, 600)

    def test_faster_and_cleaner_solves_score_higher(self):
        ratings = [1200, 1400, 1600, 1800]
        fast = rating.performance(played(ratings, {0: (5, 0), 1: (12, 0)}), 1500)
        slow = rating.performance(played(ratings, {0: (20, 0), 1: (45, 0)}), 1500)
        sloppy = rating.performance(played(ratings, {0: (5, 2), 1: (12, 2)}), 1500)
        self.assertGreater(fast, slow)
        self.assertGreater(fast, sloppy)

    def test_typical_pace_earns_no_speed_bonus(self):
        typical = rating.typical_minutes(1500, 1500, 60)
        rnd = played([1500, 2500, 2500, 2500], {0: (typical, 0)})
        self.assertEqual(rating.breakdown(rnd, 1500)["speed"], 0)

    def test_twice_as_fast_is_the_full_bonus_and_twice_as_slow_the_full_malus(self):
        def speed(minute):
            return rating.breakdown(played([1500, 2500, 2500, 2500], {0: (minute, 0)}, minutes=120), 1500)["speed"]
        typical = rating.typical_minutes(1500, 1500, 120)
        self.assertEqual(speed(typical / 2), rating.SPEED_POINTS)
        self.assertEqual(speed(typical / 10), rating.SPEED_POINTS)
        self.assertEqual(speed(typical * 2), -rating.SPEED_POINTS)

    def test_blitzing_an_easy_problem_is_worth_almost_nothing(self):
        rnd = played([800, 2500, 2500, 2500], {0: (1, 0)})
        self.assertLess(rating.breakdown(rnd, 1650)["speed"], 5)

    def test_parts_add_up_to_the_performance(self):
        rnd = played([1200, 1400, 1600, 1800], {0: (5, 1), 1: (25, 3)})
        self.assertEqual(sum(rating.breakdown(rnd, 1500).values()), rating.performance(rnd, 1500))

    def test_replay_moves_part_way_and_skips_hardcore(self):
        good = played([1200, 1400, 1600, 1800], {0: (5, 0), 1: (12, 0), 2: (25, 0), 3: (40, 0)})
        hard = played([800, 800, 800, 800], {}, hard=True)
        user = {"history": [{**good, "cf_rating": 1500}, hard]}
        rating.replay_estimates(user)
        first = user["history"][0]
        self.assertEqual(first["estimate_before"], 1500)
        expected = round(1500 + rating.UPDATE_SHARE * (first["performance"] - 1500))
        self.assertEqual(first["estimate_after"], expected)
        self.assertNotIn("performance", user["history"][1])
        self.assertEqual(user["estimate"], expected)


if __name__ == "__main__":
    unittest.main()
