import io
import json
import threading
import unittest
import zipfile
from http.client import HTTPConnection
from http.server import HTTPServer

from api.books import handler


class Api(unittest.TestCase):
    def setUp(self):
        server = HTTPServer(("127.0.0.1", 0), handler)
        self.addCleanup(server.server_close)
        thread = threading.Thread(target=server.serve_forever, args=(0.01,))
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        self.address = server.server_address

    def call(self, payload=None, status=200, mime="application/json"):
        client = HTTPConnection(*self.address, timeout=3)
        self.addCleanup(client.close)
        client.request("GET" if payload is None else "POST", "/api/books",
                       json.dumps(payload), {"Content-Type": mime})
        response = client.getresponse()
        self.assertEqual(response.status, status)
        self.assertIn("no-store", response.getheader("Cache-Control"))
        if response.getheader("Content-Type") == "application/epub+zip":
            return response.read()
        return json.loads(response.read())

    def test_flow(self):
        self.assertEqual(self.call()["mode"], "mock")
        rows = self.call(dict(operation="search", query="Luz Bruma"))
        self.assertEqual(len(rows), 3)
        selected = rows[1]
        self.assertNotIn("ref", selected)
        self.assertEqual(self.call(dict(operation="show", id=selected["id"])), selected)
        data = self.call(dict(operation="export", id=selected["id"]))
        with zipfile.ZipFile(io.BytesIO(data)) as book:
            self.assertIn("Bosque (2023)", book.read("page.xhtml").decode())

    def test_boundaries(self):
        self.call(dict(operation="export", id="unknown"), 404)
        self.call(dict(operation="search", query="a", url="extra"), 400)
        self.call(dict(operation="search", query="a" * 3000), 413)
        self.call([], 400)
        self.call({}, 415, "text/plain")
