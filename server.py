#!/usr/bin/env python3
"""Run:  python server.py            then open http://127.0.0.1:8000
      python server.py --replay   recomputes rating estimates, after tuning themecp/rating.py"""
import sys

from themecp import config, migrate, rounds, store, web

if __name__ == "__main__":
    store.init()
    if config.OLD_DATA.exists() and store.empty():
        migrate.from_json()
    if sys.argv[1:] == ["--replay"]:
        handle = store.session_handle() or sys.exit("Log in first.")
        rounds.replay(handle)
        print(f"Estimated rating for {handle}: {store.get_user(handle)['estimate']}")
    else:
        web.serve()
