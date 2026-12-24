import base64
import hashlib
import json
import os
import socketserver
import subprocess
import threading
import unittest
from unittest.mock import patch

from transport import lookup, route

key = bytes(range(32))
checksum = hashlib.sha3_256(b".onion checksum" + key + b"\x03").digest()[:2]
HOST = base64.b32encode(key + checksum + b"\x03").decode().lower() + ".onion"
ROW = dict(id="a", title="Bosque", author="Luz", edition="Sur", year=2023,
           language="es", format="EPUB", bytes=100)


class Proxy(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(3)
        self.rfile.read(self.rfile.read(2)[1])
        self.wfile.write(b"\x05\x00")
        header = self.rfile.read(5)
        self.server.target = (header[:4], self.rfile.read(header[4]), self.rfile.read(2))
        self.wfile.write(b"\x05\x00\x00\x01" + bytes(6))
        self.server.request = self.rfile.readline()
        while self.rfile.readline() not in (b"\r\n", b""):
            pass
        self.wfile.write(b"HTTP/1.0 200 OK\r\n\r\n" + json.dumps([ROW]).encode())


@patch.dict(os.environ, BOOK_ONION_HOST=HOST, NO_PROXY="*")
class Transport(unittest.TestCase):
    def test_real_curl_local_proxy(self):
        with socketserver.TCPServer(("127.0.0.1", 0), Proxy) as server:
            server.timeout = 4
            thread = threading.Thread(target=server.handle_request)
            thread.start()
            proxy = "127.0.0.1:" + str(server.server_address[1])
            with patch("transport.route", return_value=(["--socks5-hostname", proxy], "http")):
                self.assertEqual(lookup("tor", "search", "Bosque"), [ROW])
            thread.join()
            self.assertEqual(server.target, (b"\x05\x01\x00\x03", HOST.encode(), b"\x00P"))
            self.assertEqual(server.request, b"GET /catalog.json HTTP/1.1\r\n")

    @patch("transport.socket.gethostbyname", side_effect=AssertionError)
    @patch("transport.subprocess.run", side_effect=subprocess.CalledProcessError(7, "curl"))
    def test_no_fallback(self, run, dns):
        with self.assertRaises(subprocess.CalledProcessError):
            lookup("tor", "search", "Luz")
        run.assert_called_once()
        self.assertIn("--socks5-hostname", run.call_args.args[0])
        self.assertIn("127.0.0.1:9050", run.call_args.args[0])

    def test_bad_targets(self):
        for mode, host in [("direct", HOST), ("tor", "example.org"),
                           ("tor", HOST + "/"), ("tor", "z" + HOST[1:])]:
            with self.assertRaises(ValueError):
                route(mode, host)
        with patch("transport.socket.gethostbyname", return_value="127.0.0.1"):
            with self.assertRaises(ValueError):
                route("direct", "example.org")

    @patch("transport.subprocess.run")
    def test_reject_redirect_and_extra_data(self, run):
        for body in (b"[]302", json.dumps([dict(ROW, url="extra")]).encode() + b"200"):
            run.return_value.stdout = body
            with self.assertRaises(ValueError):
                lookup("tor", "show", "a")

    @patch("transport.fetch")
    def test_direct_metadata(self, fetch):
        fetch.return_value = [dict(ROW, id=str(i)) for i in range(8)]
        self.assertEqual(len(lookup("direct", "search", "luz")), 5)
        self.assertEqual(lookup("direct", "show", "6")["id"], "6")
