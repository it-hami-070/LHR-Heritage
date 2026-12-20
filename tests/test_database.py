from database.database import connect, initialise
from tests.helpers import ROOT, AppTestCase


class DatabaseTests(AppTestCase):
    def count(self, table):
        with connect(self.db_path) as db:
            return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def test_seed_content(self):
        self.assertEqual(self.count("places"), 12)
        self.assertEqual(self.count("periods"), 6)
        self.assertGreaterEqual(self.count("oral_histories"), 6)

    def test_seeding_happens_only_once(self):
        initialise(self.db_path, ROOT)
        self.assertEqual(self.count("places"), 12)

    def test_every_researched_record_has_a_source(self):
        with connect(self.db_path) as db:
            for table, column in (("places", "place_id"), ("events", "event_id"), ("oral_histories", "story_id")):
                missing = db.execute(f"""SELECT COUNT(*) FROM {table} WHERE id NOT IN
                    (SELECT {column} FROM record_sources WHERE {column} IS NOT NULL)""").fetchone()[0]
                self.assertEqual(missing, 0, table)

    def test_at_least_seven_independent_publishers(self):
        with connect(self.db_path) as db:
            publishers = {row[0] for row in db.execute("SELECT publisher FROM sources")}
        self.assertGreaterEqual(len(publishers), 7)

    def test_deleted_downloaded_photo_stays_deleted(self):
        import json
        from pathlib import Path
        from database.database import sync_photos
        photos = Path(self.folder) / "photos"
        photos.mkdir()
        (photos / "a.jpg").write_bytes(b"x")
        (photos / "credits.json").write_text(json.dumps([{"filename": "a.jpg", "title": "A",
            "gallery_section": "Landmarks", "licence": "CC0", "place": "Lahore Fort"}]))
        self.assertEqual(sync_photos(self.db_path, photos), 1)
        with connect(self.db_path) as db:
            db.execute("DELETE FROM images")
        self.assertEqual(sync_photos(self.db_path, photos), 0)
