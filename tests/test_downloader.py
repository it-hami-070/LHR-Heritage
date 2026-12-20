"""Tests the photo downloader offline by faking Wikimedia Commons' answers."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOL = Path(__file__).resolve().parent.parent / "tools" / "download_images.py"
spec = importlib.util.spec_from_file_location("download_images", TOOL)
downloader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(downloader)

FAKE_JPEG = b"\xff\xd8\xff\xe0" + b"0" * 20_000


def fake_page(title, licence):
    return {"title": title, "index": 1, "imageinfo": [{
        "mime": "image/jpeg", "thumburl": "https://upload.example/thumb.jpg",
        "url": "https://upload.example/full.jpg", "descriptionurl": "https://commons.example/" + title,
        "extmetadata": {"LicenseShortName": {"value": licence}, "Artist": {"value": "<b>A. Photographer</b>"},
                        "ImageDescription": {"value": "A fine <i>photo</i>"}}}]}


def fake_request(url, attempts=5):
    if "api.php" in url:
        pages = [fake_page("File:Badshahi Mosque.jpg", "CC BY-SA 4.0"),
                 fake_page("File:Badshahi NC.jpg", "CC BY-NC 4.0")]          # must be rejected
        return json.dumps({"query": {"pages": pages}}).encode()
    return FAKE_JPEG


class DownloaderTests(unittest.TestCase):
    def test_licence_filter(self):
        self.assertIsNone(downloader.reusable_licence({"LicenseShortName": {"value": "CC BY-NC 4.0"}}))
        self.assertTrue(downloader.reusable_licence({"LicenseShortName": {"value": "CC BY-SA 4.0"}}))
        self.assertTrue(downloader.reusable_licence({"LicenseShortName": {"value": "Public domain"}}))

    def test_thumbnail_width_is_a_standard_wikimedia_step(self):
        self.assertIn(downloader.THUMB_WIDTH, (960, 1280, 1920))

    def test_download_writes_photo_and_credits(self):
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(downloader, "PHOTO_DIR", Path(folder)), \
                mock.patch.object(downloader, "request_bytes", fake_request), \
                mock.patch.object(downloader, "WANTED", [downloader.WANTED[1]]), \
                mock.patch.object(downloader.time, "sleep"):
            self.assertEqual(downloader.main(), 0)
            credits = json.loads((Path(folder) / "credits.json").read_text(encoding="utf-8"))
            self.assertEqual(credits[0]["filename"], "badshahi.jpg")
            self.assertEqual(credits[0]["place"], "Badshahi Mosque")
            self.assertEqual(credits[0]["licence"], "CC BY-SA 4.0")
            self.assertTrue((Path(folder) / "badshahi.jpg").read_bytes().startswith(b"\xff\xd8\xff"))


if __name__ == "__main__":
    unittest.main()
