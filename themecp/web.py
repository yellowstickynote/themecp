"""The local web server: the page, its JSON API, and a background judge."""
import json
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import config, roadmap, rounds, views

PAGES = {"/": ("index.html", "text/html"), "/static/style.css": ("style.css", "text/css"),
         "/static/app.js": ("app.js", "text/javascript")}
GETS = {"/api/state": views.play, "/api/history": views.history,
        "/api/upsolve": views.upsolve, "/api/profile": views.profile,
        "/api/roadmap": roadmap.view}
# POST path -> (action taking the request body, view sent back)
POSTS = {"/api/start": (rounds.start, views.play),
         "/api/login": (rounds.login, views.play),
         "/api/logout": (lambda body: rounds.logout(), views.play),
         "/api/check": (lambda body: rounds.check(), views.play),
         "/api/end": (lambda body: rounds.check(force=True), views.play),
         "/api/upsolve/refresh": (lambda body: rounds.refresh_upsolved(), views.upsolve),
         **{"/api/roadmap/" + name: (action, roadmap.view) for name, action in roadmap.ACTIONS.items()}}
DISCONNECTS = (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json"):
        payload = body if isinstance(body, bytes) else json.dumps(body).encode()
        try:
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
        except DISCONNECTS:
            pass  # the browser left (reload, closed tab) before we answered

    def local(self):  # blocks other websites from reaching this server by another name
        return self.headers.get("Host") in (f"127.0.0.1:{config.PORT}", f"localhost:{config.PORT}")

    def do_GET(self):
        if not self.local():
            self.send(403, {})
        elif self.path in PAGES:
            name, kind = PAGES[self.path]
            self.send(200, (config.STATIC / name).read_bytes(), kind)
        elif self.path in GETS:
            self.send(200, GETS[self.path]())
        else:
            self.send(404, {})

    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type") != "application/json":
            return self.send(403, {})
        if self.path not in POSTS:
            return self.send(404, {})
        action, view = POSTS[self.path]
        try:
            action(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send(200, view())
        except ValueError as e:
            self.send(400, {"error": str(e)})
        except Exception:
            traceback.print_exc()
            self.send(500, {"error": "Server error. The terminal has the details."})

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        if isinstance(sys.exc_info()[1], DISCONNECTS):
            return  # the browser hung up; nothing to report
        super().handle_error(request, client_address)


def watch():
    """Keeps judging the open round even if the browser tab is closed."""
    while True:
        time.sleep(8)
        try:
            rounds.check()
        except Exception as e:
            print("Check failed:", e)


def serve():
    threading.Thread(target=watch, daemon=True).start()
    server = Server(("127.0.0.1", config.PORT), Handler)
    print(f"Open http://127.0.0.1:{config.PORT}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
