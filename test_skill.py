import os
from unittest.mock import patch
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


@patch.dict(os.environ, BOOK_MODE="mock")
class Skill(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cwd = Path(folder.name)

    def cli(self, *args, ok=True):
        script = Path(__file__).resolve().with_name("book.py")
        result = subprocess.run([sys.executable, str(script), *args],
                                cwd=self.cwd, capture_output=True, text=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)

    def test_separate_turns(self):
        rows = self.cli("search", "Luz Bruma")
        self.assertEqual(len(rows), 3)
        selected = rows[1]
        self.assertNotIn("ref", selected)
        self.assertEqual(self.cli("show", selected["id"]), selected)
        path = Path(self.cli("export", selected["id"])["path"])
        with ZipFile(path) as book:
            self.assertIn("Bosque (2023)", book.read("page.xhtml").decode())
        self.cli("export", selected["id"], ok=False)

    def test_filtered_and_invalid(self):
        self.assertEqual(self.cli("search", "Desierto")[0]["id"], "2025")
        self.assertEqual(self.cli("search", "--", "--help"), [])
        self.cli("export", "../otro", ok=False)
        self.assertEqual(list(self.cwd.iterdir()), [])
