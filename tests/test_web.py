"""Requests as browsers send them: each one's cookie decides who is asking."""
import json
import threading
import unittest
import urllib.error
import urllib.request
from unittest import mock

from themecp import config, rounds, store, web
from tests.helpers import TempDB


class WebTest(TempDB):
    def setUp(self):
        super().setUp()
        self.server = web.Server(("127.0.0.1", 0), web.Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        for target, name, value in [(config, "PORT", self.server.server_port),
                                    (rounds, "api", lambda m: [{"handle": m.split("=")[1], "rating": 1500}])]:
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        super().tearDown()

    def ask(self, path, body=None, cookie=""):
        headers = {"Cookie": cookie, "Content-Type": "application/json"}
        data = None if body is None else json.dumps(body).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(self.url + path, data, headers)) as r:
                return r.status, json.load(r), (r.headers["Set-Cookie"] or "").split(";")[0]
        except urllib.error.HTTPError as e:
            with e:
                return e.code, json.load(e), ""

    def test_two_browsers_stay_two_people(self):
        _, a, first = self.ask("/api/login", {"handle": "Ann"})
        _, b, second = self.ask("/api/login", {"handle": "Bob"})
        self.assertEqual((a["handle"], b["handle"]), ("Ann", "Bob"))
        self.assertEqual(self.ask("/api/state", cookie=first)[1]["handle"], "Ann")
        self.assertEqual(self.ask("/api/state", cookie="x=1; " + second)[1]["handle"], "Bob")
        _, out, gone = self.ask("/api/logout", {}, first)
        self.assertEqual((out["handle"], gone), (None, "handle="))

    def test_pages_need_a_known_handle(self):
        for cookie in ("", "handle=stranger", "handle=' OR 1=1"):
            self.assertIsNone(self.ask("/api/state", cookie=cookie)[1]["handle"])
            self.assertEqual(self.ask("/api/group", cookie=cookie)[:2], (400, {"error": "Log in first."}))
            self.assertEqual(self.ask("/api/start", {}, cookie)[0], 400)
        self.assertEqual(store.handles(), [])

    def test_profiles_of_other_members(self):
        cookie = self.ask("/api/login", {"handle": "Ann"})[2]
        self.ask("/api/login", {"handle": "Bob"})
        self.assertEqual(self.ask("/api/profile?handle=bob", cookie=cookie)[1]["handle"], "Bob")
        self.assertEqual(self.ask("/api/profile", cookie=cookie)[1]["handle"], "Ann")
        self.assertEqual(self.ask("/api/profile?handle=nobody", cookie=cookie)[0], 400)
        self.assertEqual(self.ask("/api/profile?handle=Bob")[:2], (400, {"error": "Log in first."}))

    def test_every_static_file_is_served(self):
        for path, (name, kind) in web.PAGES.items():
            with urllib.request.urlopen(self.url + path) as r:
                self.assertEqual(r.headers.get_content_type(), kind)
                self.assertEqual(r.read(), (config.STATIC / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
