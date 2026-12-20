"""The study roadmap: units from roadmap.json, progress from the database. Everything is ticked by hand.

roadmap.json holds {"units": [...], "pauses": [...]}; see the README for the fields.
"""
import json
import time
from datetime import date, timedelta
from urllib.parse import urlparse

from . import config, store


def load():
    """The roadmap file, or None without one."""
    return json.loads(config.ROADMAP.read_text()) if config.ROADMAP.exists() else None


def build(data, saved, today):
    """What the page shows. A problem marked "before" counts as solved until it is unticked."""
    items, skipped = saved["items"], saved["skipped"]

    def done(i, before=False):
        tick = items.get(i, {}).get("done")
        return bool(before if tick is None else tick)

    units, returns = [], []
    for u in data["units"]:
        problems = []
        added = [{"id": f'own:{a["id"]}', "name": a["name"], "url": a["url"], "core": False, "own": True}
                 for a in saved["added"] if a["unit"] == u["title"]]
        for p in u["variations"] + added:
            core = items.get(p["id"], {}).get("core")
            problems.append({**p, "core": p["core"] if core is None else bool(core),
                             "done": done(p["id"], p.get("before")),
                             "before": bool(p.get("before")) and items.get(p["id"], {}).get("done") is None})
        reading = []
        for n, (site, links) in enumerate(u["links"].items()):
            for name, link, *star in links:  # the first site is starred, and any link ending in true
                core = items.get("read:" + link, {}).get("core")
                reading.append({"id": "read:" + link, "site": site, "name": name, "url": link,
                                "core": n == 0 or any(star) if core is None else bool(core),
                                "done": done("read:" + link)})
        tasks = [{"id": "task:" + t, "name": t, "done": done("task:" + t)} for t in u.get("tasks", [])]
        core = [p for p in problems if p["core"]]
        finished = bool(core) and all(p["done"] for p in core)
        status = "skipped" if u["title"] in skipped else "done" if finished else "open"
        docs = [r for r in reading if r["core"]]
        ticked = any(items.get(x["id"], {}).get("done") for x in problems + reading + tasks)
        stage = (status if status != "open" else "read" if docs and all(r["done"] for r in docs)
                 else "started" if ticked else "new")
        units.append({**{k: u[k] for k in ("n", "title", "block", "why", "start", "end")},
                      "status": status, "stage": stage, "problems": problems, "reading": reading, "tasks": tasks,
                      "core_done": sum(p["done"] for p in core), "core_total": len(core),
                      "docs_done": sum(r["done"] for r in docs), "docs_total": len(docs)})

        # Return problems count from the day the unit was finished. A unit that was only started keeps
        # the planned dates; one that was skipped or never touched brings none back.
        ticks = [items[i]["at"] for i in [x["id"] for x in problems + reading]
                 if items.get(i, {}).get("done")]
        if status == "skipped" or not (finished or ticks):
            continue
        last = max((items[p["id"]]["at"] for p in core if items.get(p["id"], {}).get("done")), default=None)
        for p in u["returns"]:
            due = p["due"]
            if finished and last:
                due = min(date.fromtimestamp(last) + timedelta(weeks=p["weeks"]),
                          date.fromisoformat(data["units"][-1]["end"]) + timedelta(weeks=3)).isoformat()
            if not done(p["id"], p.get("before")):
                returns.append({**{k: p.get(k) for k in ("id", "name", "url", "rating", "level")}, "due": due})

    now = today.isoformat()
    chosen = next((u for u in units if u["title"] == saved["current"]), None)
    current = chosen or next((u for u in units if u["status"] == "open"), units[-1])
    returns.sort(key=lambda r: r["due"])
    due = [r for r in returns if r["due"] <= now]
    return {"units": units, "current": current["n"], "returns": due,  # their unit stays hidden on purpose
            "next_return": next((r["due"] for r in returns if r["due"] > now), None),
            "next": next_step(units, current, due), "today": now, "starts": data["units"][0]["start"],
            "pause": next((p for p in data["pauses"] if p["start"] <= now <= p["end"]), None),
            "finished": sum(u["status"] != "open" for u in units),
            "planned": sum(u["end"] < now for u in units),
            "note": saved["note"], "note_at": saved["note_at"]}


def next_step(units, unit, due):
    """The one thing to do now."""
    if due:
        return {"kind": "return", **due[0]}
    if unit["status"] == "open":
        unread = [r for r in unit["reading"] if r["core"] and not r["done"]]
        if unread:
            return {"kind": "read", **unread[0]}
        left = [p for p in unit["problems"] if p["core"] and not p["done"]]
        if left:
            return {"kind": "solve", **left[0]}
    task = next((t for t in unit["tasks"] if not t["done"]), None)
    if task and unit["status"] != "skipped":
        return {"kind": "task", **task}
    later = [u for u in units if u["status"] == "open"]
    after = next((u for u in later if u["n"] > unit["n"]), later[0] if later else None)
    return {"kind": "unit", "n": after["n"], "name": after["title"]} if after else {"kind": "end"}


def view():
    data = load()
    return build(data, store.roadmap(), date.today()) if data else {"units": []}


# ---------- actions, each with the request body ----------

def _unit(title):
    data = load()
    if not data or title not in [u["title"] for u in data["units"]]:
        raise ValueError("No such unit.")
    return title


def _item(i):
    data = load() or {"units": []}
    known = {f'own:{a["id"]}' for a in store.roadmap()["added"]}
    for u in data["units"]:
        known |= {p["id"] for p in u["variations"] + u["returns"]} | {"task:" + t for t in u.get("tasks", [])}
        known |= {"read:" + link for links in u["links"].values() for _, link, *_ in links}
    if i not in known:
        raise ValueError("No such item.")
    return i


def tick(body):
    store.save_roadmap_item(_item(body["id"]), "done", bool(body["done"]), int(time.time()))


def move(body):
    store.save_roadmap_item(_item(body["id"]), "core", bool(body["core"]))


def skip(body):
    store.skip_roadmap_unit(_unit(body["unit"]), bool(body["skipped"]), int(time.time()))


def choose(body):
    store.save_roadmap_state(current=_unit(body["unit"]))


def note(body):
    text = str(body["text"]).strip()[:500]
    store.save_roadmap_state(note=text, note_at=int(time.time()) if text else None)


def add(body):
    link, name = str(body["url"]).strip(), str(body["name"]).strip()
    parsed = urlparse(link)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Paste the full link, starting with https://")
    if not name:
        raise ValueError("Give the problem a name.")
    store.add_roadmap_problem(_unit(body["unit"]), name[:200], link)


def remove(body):
    i = _item(body["id"])
    if not i.startswith("own:"):
        raise ValueError("Only problems you added can be removed.")
    store.remove_roadmap_problem(int(i[4:]))


ACTIONS = {"tick": tick, "move": move, "skip": skip, "choose": choose, "note": note, "add": add, "remove": remove}
