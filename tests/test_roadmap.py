import json
import time
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

from themecp import config, roadmap, store
from tests.helpers import TempDB


def problem(i, core=True, **extra):
    return {"id": i, "name": "P" + i, "url": "https://example.com/" + i, "variation": "v", "sign": "s",
            "core": core, "rating": 1800, **extra}


def unit(n, start, end, **extra):
    return {"n": n, "title": f"Unit {n}", "block": "A", "why": "w", "start": start, "end": end,
            "links": {"Site": [["Text", f"https://example.com/read{n}"]]}, "tasks": [],
            "variations": [problem(f"cf:{n}A"), problem(f"cf:{n}B"), problem(f"cf:{n}C", core=False)],
            "returns": [{**problem(f"cf:{n}R"), "due": "2027-02-01", "weeks": 3}], **extra}


DATA = {"units": [unit(1, "2027-01-04", "2027-01-10", tasks=["Template"]), unit(2, "2027-01-18", "2027-01-24")],
        "pauses": [{"title": "Catch up", "start": "2027-01-11", "end": "2027-01-17"}]}


class RoadmapTest(TempDB):
    def setUp(self):
        super().setUp()
        self.old, config.ROADMAP = config.ROADMAP, Path(self.tmp.name) / "roadmap.json"
        config.ROADMAP.write_text(json.dumps(DATA))
        store.add_user("Tester", None)
        store.add_user("Friend", None)

    def tearDown(self):
        config.ROADMAP = self.old
        super().tearDown()

    def see(self, day="2027-01-05", who="Tester"):
        return roadmap.build(roadmap.load(), store.roadmap(who), date.fromisoformat(day))

    def tick(self, *ids, done=True):
        for i in ids:
            roadmap.tick("Tester", {"id": i, "done": done})

    def finish(self, n, done=True):
        roadmap.finish("Tester", {"unit": f"Unit {n}", "done": done})

    def test_next_step_goes_from_reading_to_problems_to_tasks_to_marking_done(self):
        steps = []
        for _ in range(7):
            step = self.see()["next"]
            steps.append((step["kind"], step.get("id", step["name"])))
            if step["kind"] == "finish":
                self.finish(step["n"])
            elif step["kind"] != "unit":
                self.tick(step["id"])
        self.assertEqual(steps, [("read", "read:https://example.com/read1"), ("solve", "cf:1A"), ("solve", "cf:1B"),
                                 ("task", "task:Template"), ("finish", "Unit 1"),
                                 ("read", "read:https://example.com/read2"), ("solve", "cf:2A")])

    def test_ticking_everything_never_finishes_a_unit(self):
        self.tick("cf:1A", "cf:1B", "cf:1C", "task:Template")  # all problems, but nothing read
        first = self.see()["units"][0]
        self.assertEqual((first["status"], first["stage"], self.see()["finished"]), ("open", "started", 0))
        self.finish(1)
        self.assertEqual((self.see()["units"][0]["status"], self.see()["finished"]), ("done", 1))
        self.finish(1, done=False)
        self.assertEqual(self.see()["units"][0]["status"], "open")

    def test_a_unit_is_done_or_skipped_never_both(self):
        self.finish(1)
        roadmap.skip("Tester", {"unit": "Unit 1", "skipped": True})
        self.assertEqual(self.see()["units"][0]["status"], "skipped")
        self.finish(1)
        self.assertEqual(self.see()["units"][0]["status"], "done")
        roadmap.skip("Tester", {"unit": "Unit 1", "skipped": False})  # not skipped: stays done
        self.assertEqual(self.see()["units"][0]["status"], "done")

    def test_a_unit_is_read_only_when_every_starred_document_is(self):
        data = json.loads(json.dumps(DATA))
        data["units"][0]["links"] = {"First": [["a", "https://e.com/a"], ["b", "https://e.com/b"]],
                                     "Second": [["c", "https://e.com/c"], ["d", "https://e.com/d", True]]}
        config.ROADMAP.write_text(json.dumps(data))
        stage = lambda: self.see()["units"][0]["stage"]
        self.assertEqual([r["core"] for r in self.see()["units"][0]["reading"]], [True, True, False, True])
        self.assertEqual(stage(), "new")
        self.tick("read:https://e.com/a")
        self.assertEqual((stage(), self.see()["next"]["name"]), ("started", "b"))
        self.tick("read:https://e.com/b")
        self.assertEqual((stage(), self.see()["next"]["name"]), ("started", "d"))
        roadmap.move("Tester", {"id": "read:https://e.com/d", "core": False})
        self.assertEqual((stage(), self.see()["next"]["kind"]), ("read", "solve"))
        self.tick("cf:1A", "cf:1B")
        self.assertEqual(stage(), "read")  # not done until marked
        self.finish(1)
        self.assertEqual(stage(), "done")
        roadmap.skip("Tester", {"unit": "Unit 1", "skipped": True})
        self.assertEqual(stage(), "skipped")

    def test_a_chosen_unit_stays_current_after_it_is_finished(self):
        roadmap.choose("Tester", {"unit": "Unit 1"})
        self.tick("cf:1A", "cf:1B")
        self.finish(1)
        seen = self.see()
        self.assertEqual((seen["current"], seen["next"]["kind"]), (1, "task"))
        self.tick("task:Template")
        self.assertEqual(self.see()["next"], {"kind": "unit", "n": 2, "name": "Unit 2"})

    def test_optional_problems_are_not_counted_and_can_be_moved(self):
        self.tick("cf:1A", "cf:1B")
        self.assertEqual(self.see()["units"][0]["core_done"], 2)
        roadmap.move("Tester", {"id": "cf:1C", "core": True})
        self.assertEqual(self.see()["units"][0]["core_total"], 3)

    def test_problems_solved_before_count_until_unticked(self):
        store.save_roadmap_item("Tester", "cf:1A", "done", True)  # no date
        first = self.see()["units"][0]
        self.assertEqual((first["core_done"], first["problems"][0]["before"]), (1, True))
        self.tick("cf:1A", done=False)
        self.assertEqual(self.see()["units"][0]["core_done"], 0)

    def test_the_calendar_counts_units_and_skips_pauses(self):
        self.assertEqual([self.see(d)["planned"] for d in ("2027-01-10", "2027-01-11", "2027-01-24", "2027-01-25")],
                         [0, 1, 1, 2])
        self.assertEqual(self.see("2027-01-12")["pause"]["title"], "Catch up")
        roadmap.skip("Tester", {"unit": "Unit 2", "skipped": True})
        self.assertEqual((self.see()["finished"], self.see()["units"][1]["status"]), (1, "skipped"))
        roadmap.skip("Tester", {"unit": "Unit 2", "skipped": False})
        self.assertEqual(self.see()["finished"], 0)

    def test_return_problems_follow_the_day_the_unit_was_marked_done(self):
        self.assertIsNone(self.see()["next_return"])  # nothing started
        self.tick("cf:1A", "cf:1B")
        self.assertEqual(self.see()["next_return"], "2027-02-01")  # started, not done: the planned date
        self.finish(1)
        due = datetime.fromtimestamp(time.time(), config.TZ).date() + timedelta(weeks=3)
        latest = date(2027, 1, 24) + timedelta(weeks=3)
        due = min(due, latest)
        self.assertEqual(self.see("2026-01-01")["next_return"], due.isoformat())
        seen = self.see(due.isoformat())
        self.assertEqual(seen["next"]["id"], "cf:1R")
        self.assertNotIn("Unit", json.dumps([seen["next"], seen["returns"]]))  # its topic stays hidden
        self.assertNotIn("cf:1R", json.dumps(seen["units"]))
        self.tick("cf:1R")
        self.assertEqual(self.see(due.isoformat())["returns"], [])

    def test_a_skipped_unit_brings_nothing_back(self):
        self.tick("cf:1A")
        roadmap.skip("Tester", {"unit": "Unit 1", "skipped": True})
        self.assertEqual((self.see("2027-12-01")["returns"], self.see()["current"]), ([], 2))

    def test_own_problems(self):
        roadmap.add("Tester", {"unit": "Unit 1", "url": " https://example.com/x ", "name": "Mine"})
        mine = self.see()["units"][0]["problems"][-1]
        self.assertEqual((mine["url"], mine["core"], mine["done"]), ("https://example.com/x", False, False))
        self.tick(mine["id"])
        roadmap.remove("Tester", {"id": mine["id"]})
        roadmap.add("Tester", {"unit": "Unit 1", "url": "https://example.com/y", "name": "Another"})
        self.assertFalse(self.see()["units"][0]["problems"][-1]["done"])  # no tick left over

    def test_bad_input_is_refused(self):
        for action, body in [(roadmap.add, {"unit": "Unit 1", "url": "javascript:alert(1)", "name": "x"}),
                             (roadmap.add, {"unit": "Unit 1", "url": "https://a.b/c", "name": " "}),
                             (roadmap.add, {"unit": "Nope", "url": "https://a.b/c", "name": "x"}),
                             (roadmap.tick, {"id": "cf:9Z", "done": True}),
                             (roadmap.remove, {"id": "cf:1A"}), (roadmap.choose, {"unit": "Nope"}),
                             (roadmap.finish, {"unit": "Nope", "done": True})]:
            with self.assertRaises(ValueError):
                action("Tester", body)

    def test_everyone_has_their_own_progress(self):
        self.finish(1)
        roadmap.skip("Tester", {"unit": "Unit 2", "skipped": True})
        roadmap.note("Tester", {"text": "mine"})
        roadmap.add("Tester", {"unit": "Unit 1", "url": "https://example.com/x", "name": "Mine"})
        own = self.see()["units"][0]["problems"][-1]["id"]
        with self.assertRaises(ValueError):
            roadmap.remove("Friend", {"id": own})
        friend = self.see(who="Friend")
        self.assertEqual((friend["finished"], friend["note"], len(friend["units"][0]["problems"])), (0, None, 3))
        self.assertEqual(self.see()["finished"], 2)

    def test_note(self):
        roadmap.note("Tester", {"text": " try the greedy first "})
        roadmap.choose("Tester", {"unit": "Unit 2"})
        self.assertEqual((self.see()["note"], self.see()["current"]), ("try the greedy first", 2))
        roadmap.note("Tester", {"text": ""})
        self.assertIsNone(self.see()["note_at"])

    def test_no_file_no_page(self):
        config.ROADMAP.unlink()
        self.assertEqual(roadmap.view("Tester"), {"units": []})


if __name__ == "__main__":
    unittest.main()
