#!/usr/bin/env python3
"""Run:  python server.py              then open http://127.0.0.1:8000
      python server.py --backfill   adds problem metadata to rounds saved by older versions"""
import sys

from themecp import rounds, web

if __name__ == "__main__":
    if sys.argv[1:] == ["--backfill"]:  # run with the server stopped
        rounds.backfill()
    else:
        web.serve()
