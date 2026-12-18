"""Saved data: data.json, read and written whole."""
import json
import os
import threading

from . import config

lock = threading.RLock()  # hold while reading, changing and saving, so changes don't overlap


def load():
    return json.loads(config.DATA.read_text()) if config.DATA.exists() else {"handle": None, "users": {}}


def save(data):
    tmp = config.DATA.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1))
    os.replace(tmp, config.DATA)  # atomic, so a crash can't leave half a file


def current_user(data):
    return data["users"].get((data["handle"] or "").lower(), {})
