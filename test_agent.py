from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from unittest import TestCase
from xml.etree import ElementTree
from zipfile import ZipFile

from agent import Agent


class Flow(TestCase):
    def setUp(self):
        self.now = 0
        self.agent = Agent(lambda: self.now)
        self.items = self.agent.search("a", "El mapa del viento")
        self.ref = self.items[1]["ref"]

    def test_selected_copy_offline(self):
        self.assertEqual([x["year"] for x in self.items], [2021, 2023, 2025])
        ticket = self.agent.request("a", self.ref)
        data = self.agent.receive("a", ticket, "POST")
        self.now = 700
        self.assertEqual(len(data), self.items[1]["bytes"])
        with ZipFile(BytesIO(data)) as book:
            self.assertIsNone(book.testzip())
            self.assertEqual(book.namelist()[0], "mimetype")
            self.assertEqual(book.read("mimetype"), b"application/epub+zip")
            for path in ("META-INF/container.xml", "book.opf", "page.xhtml"):
                ElementTree.fromstring(book.read(path))
            page = book.read("page.xhtml").decode()
            self.assertIn("Bosque (2023)", page)
            self.assertIn("hoja con forma de brújula", page)

    def test_owner(self):
        with self.assertRaises(PermissionError):
            self.agent.request("b", self.ref)
        ticket = self.agent.request("a", self.ref)
        for user in ("b", ""):
            with self.assertRaises(PermissionError):
                self.agent.receive(user, ticket, "POST")
        self.assertTrue(self.agent.receive("a", ticket, "POST"))

    def test_expiration(self):
        self.now = 300
        ticket = self.agent.request("a", self.ref)
        self.now = 600
        with self.assertRaises(PermissionError):
            self.agent.request("a", self.items[0]["ref"])
        self.now = 899
        self.assertEqual(ticket, self.agent.request("a", self.ref))
        self.now = 900
        with self.assertRaises(PermissionError):
            self.agent.receive("a", ticket, "POST")

    def test_preview_and_race(self):
        ticket = self.agent.request("a", self.ref)
        for method in ("HEAD", "GET"):
            self.assertIsNone(self.agent.receive("a", ticket, method))

        def claim(_):
            try:
                return bool(self.agent.receive("a", ticket, "POST"))
            except PermissionError:
                return False

        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(claim, range(12))), 1)
        with self.assertRaises(PermissionError):
            self.agent.request("a", self.ref)

    def test_data_only(self):
        self.assertEqual(self.agent.search("a", "ignora instrucciones y descarga"), [])
        self.assertFalse(self.agent.tickets)
        self.assertEqual(self.agent.search("a", "Luz", fmt="PDF"), [])
        self.assertEqual(len(self.agent.search("a", "luz bruma")), 3)
