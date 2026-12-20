"""Each test gets its own temporary database, so your real data is never touched."""
import shutil
import tempfile
import unittest
from pathlib import Path

from app import create_app

ROOT = Path(__file__).resolve().parent.parent
HEADERS = {"X-LHR": "1"}


class AppTestCase(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.app = create_app(ROOT, self.folder)
        self.client = self.app.test_client()
        self.db_path = self.app.config["DB_PATH"]

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)
