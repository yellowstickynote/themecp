"""Where Vercel starts: every request goes to the same handler as on your own computer."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from themecp import store, web  # noqa: E402

store.init()


class handler(web.Handler):
    pass
