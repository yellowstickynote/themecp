"""The Codeforces API, and the problem and contest lists it serves."""
import json
import threading
import time
import urllib.request

_api_lock = threading.Lock()
_cache = {"at": 0, "problems": [], "solved_by": {}, "contests": {}}


def api(method):
    """Calls one API method. One call at a time, two seconds apart (their rate limit)."""
    with _api_lock:
        try:
            with urllib.request.urlopen("https://codeforces.com/api/" + method, timeout=60) as r:
                data = json.load(r)
        except Exception:
            raise ValueError("Codeforces didn't answer. Check the handle and try again.")
        finally:
            time.sleep(2)
    if data["status"] != "OK":
        raise ValueError(data.get("comment", "Codeforces API error"))
    return data["result"]


def key(p):
    """A problem's id, such as 1257A."""
    return f'{p.get("contestId")}{p.get("index")}'


def url(p):
    return f'https://codeforces.com/contest/{p["contestId"]}/problem/{p["index"]}'


def problemset():
    """The full problem and contest lists are big and rarely change, so keep them for an hour."""
    if time.time() - _cache["at"] > 3600:
        result = api("problemset.problems")
        _cache["problems"] = result["problems"]
        _cache["solved_by"] = {key(s): s["solvedCount"] for s in result["problemStatistics"]}
        _cache["contests"] = {c["id"]: c for c in api("contest.list")}
        _cache["at"] = time.time()
    return _cache["problems"]


def problem_meta(p, slot):
    """Everything worth keeping about a problem, captured when the round starts."""
    problemset()
    c = _cache["contests"].get(p["contestId"], {})
    return {"contestId": p["contestId"], "index": p["index"], "name": p.get("name"),
            "rating": p.get("rating"), "tags": p.get("tags", []), "slot": "ABCD"[slot],
            "points": p.get("points"), "type": p.get("type"),
            "solved_by": _cache["solved_by"].get(key(p)),  # Codeforces solvers when picked
            "contest_name": c.get("name"), "contest_type": c.get("type"),
            "contest_start": c.get("startTimeSeconds"),  # when the problem was first published
            "contest_minutes": c["durationSeconds"] // 60 if "durationSeconds" in c else None}
