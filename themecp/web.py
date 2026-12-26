"""The web server: the page and its JSON API. The same Handler runs on Vercel and on your computer.

A cookie holds the handle someone logged in with. There are no passwords.
"""
import json
import re
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from . import config, roadmap, rounds, store, views

PAGES = {"/": ("index.html", "text/html"), "/static/style.css": ("style.css", "text/css"),
         "/static/app.js": ("app.js", "text/javascript"),
         "/static/codeforces.png": ("codeforces.png", "image/png")}
GETS = {"/api/state": views.play, "/api/history": views.history,
        "/api/upsolve": views.upsolve, "/api/profile": views.profile,
        "/api/roadmap": roadmap.view, "/api/group": views.group}
# POST path -> (action taking the user and the request body, view sent back)
POSTS = {"/api/start": (rounds.start, views.play),
         "/api/check": (lambda handle, body: rounds.check(handle), views.play),
         "/api/end": (lambda handle, body: rounds.check(handle, force=True), views.play),
         "/api/upsolve/refresh": (lambda handle, body: rounds.refresh_upsolved(handle), views.upsolve),
         "/api/group/refresh": (lambda handle, body: rounds.check_overdue(), views.group),
         **{"/api/roadmap/" + name: (action, roadmap.view) for name, action in roadmap.ACTIONS.items()}}
DISCONNECTS = (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)
COOKIE = "handle={}; Path=/; Max-Age={}; HttpOnly; SameSite=Lax"
YEAR = 365 * 86400


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json", cookie=None):
        payload = body if isinstance(body, bytes) else json.dumps(body).encode()
        try:
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            if cookie:
                self.send_header("Set-Cookie", cookie)
            self.end_headers()
            self.wfile.write(payload)
        except DISCONNECTS:
            pass  # the browser left (reload, closed tab) before we answered

    def local(self):  # on your computer: blocks other websites from reaching this server by another name
        return config.HOSTED or self.headers.get("Host") in (f"127.0.0.1:{config.PORT}", f"localhost:{config.PORT}")

    def user(self):
        """The logged-in handle, or None."""
        found = re.search(r"(?:^|;\s*)handle=([\w.-]{1,24})(?:;|$)", self.headers.get("Cookie") or "")
        user = found and store.get_user(found[1])
        return user["handle"] if user else None

    def guarded(self, answer):
        """Runs answer, turning its errors into messages for the page."""
        try:
            answer()
        except ValueError as e:
            self.send(400, {"error": str(e)})
        except Exception:
            traceback.print_exc()
            self.send(500, {"error": "Server error. The log has the details."})

    def do_GET(self):
        path, _, query = self.path.partition("?")
        if not self.local():
            self.send(403, {})
        elif path in PAGES:
            name, kind = PAGES[path]
            self.send(200, (config.STATIC / name).read_bytes(), kind)
        elif path == "/api/profile" and "handle" in parse_qs(query):
            self.guarded(lambda: self.someone(parse_qs(query)["handle"][0]))
        elif path in GETS:
            self.guarded(lambda: self.view(GETS[path], self.user()))
        else:
            self.send(404, {})

    def view(self, view, handle, cookie=None):
        if not handle and view is not views.play:
            raise ValueError("Log in first.")
        self.send(200, view(handle), cookie=cookie)

    def someone(self, handle):
        """Another member's profile, for anyone logged in."""
        if not self.user():
            raise ValueError("Log in first.")
        user = store.get_user(handle)
        if not user:
            raise ValueError(f"No member called {handle}.")
        self.send(200, views.profile(user["handle"]))

    def do_POST(self):
        path = self.path.partition("?")[0]
        if not self.local() or self.headers.get("Content-Type") != "application/json":
            return self.send(403, {})
        if path not in POSTS and path not in ("/api/login", "/api/logout"):
            return self.send(404, {})
        self.guarded(lambda: self.act(path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))

    def act(self, path, body):
        if path == "/api/login":
            handle = rounds.login(body)
            return self.view(views.play, handle, COOKIE.format(handle, YEAR))
        if path == "/api/logout":
            return self.view(views.play, None, COOKIE.format("", 0))
        handle = self.user()
        if not handle:
            raise ValueError("Log in first.")
        action, view = POSTS[path]
        action(handle, body)
        self.view(view, handle)

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        if isinstance(sys.exc_info()[1], DISCONNECTS):
            return  # the browser hung up; nothing to report
        super().handle_error(request, client_address)


def serve():
    server = Server(("127.0.0.1", config.PORT), Handler)
    print(f"Open http://127.0.0.1:{config.PORT}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
