"""One-off: moves data.json (the store before SQLite) into the database."""
import json

from . import config, store
from .cf import key


def from_json():
    data = json.loads(config.OLD_DATA.read_text())
    for lowered, u in data["users"].items():
        handle = data["handle"] if (data["handle"] or "").lower() == lowered else lowered
        handle = store.add_user(handle, u.get("first_rating"))
        store.update_user(handle, level=u.get("level"), estimate=u.get("estimate"),
                          upsolve_checked=u.get("upsolve_checked"))
        problems = {}
        for r in u.get("history", []):
            store.save_round({**r, "handle": handle, "finished": r.get("finished") or r["end"]})
            problems.update({key(p): p for p in r["problems"]})
        if u.get("round"):
            store.save_round({**u["round"], "handle": handle})
        store.add_upsolves(handle, [(problems[k]["contestId"], problems[k]["index"], t)
                                    for k, t in u.get("upsolved", {}).items() if k in problems])
    if data["handle"]:
        store.set_session(store.get_user(data["handle"])["handle"])
    done = config.OLD_DATA.with_name("data.json.migrated")
    config.OLD_DATA.rename(done)
    print(f"Moved {config.OLD_DATA.name} into {config.DB.name}; the old file is now {done.name}.")
