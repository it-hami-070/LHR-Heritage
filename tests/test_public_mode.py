import os
import shutil
import tempfile
import unittest
from unittest.mock import patch

from app import create_app
from tests.helpers import ROOT


class PublicModeTests(unittest.TestCase):
    def test_public_read_only_blocks_mutations_but_keeps_read_routes(self):
        folder = tempfile.mkdtemp()
        try:
            with patch.dict(os.environ, {"LHR_PUBLIC_READ_ONLY": "1"}):
                app = create_app(ROOT, folder)
            client = app.test_client()
            self.assertEqual(client.get("/").status_code, 200)
            self.assertEqual(client.get("/api/places").status_code, 200)
            response = client.post(
                "/api/records/places",
                json={"name": "Test place"},
                headers={"X-LHR": "1"},
            )
            self.assertEqual(response.status_code, 403)
            self.assertTrue(app.config["PUBLIC_READ_ONLY"])
        finally:
            shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
