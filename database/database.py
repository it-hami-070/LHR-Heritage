"""All SQLite code lives here, so the rest of the program never writes SQL setup."""
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def connect(db_path):
    """Open the database, save changes if all went well, and always close it."""
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row           # rows behave like dictionaries
    connection.execute("PRAGMA foreign_keys = ON")  # enforce relationships
    try:
        with connection:                            # commit or roll back
            yield connection
    finally:
        connection.close()


def insert(connection, table, values):
    """Insert a dictionary as one row and return the new id.
    Table and column names come only from our own code, never from the user."""
    columns = ", ".join(values)
    marks = ", ".join("?" for _ in values)
    cursor = connection.execute(f"INSERT INTO {table} ({columns}) VALUES ({marks})", list(values.values()))
    return cursor.lastrowid


def initialise(db_path, resource_dir):
    """Create the tables and, on the very first run, add the researched records."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema = (Path(resource_dir) / "database" / "schema.sql").read_text(encoding="utf-8")
    with connect(db_path) as db:
        db.executescript(schema)
        if db.execute("PRAGMA user_version").fetchone()[0] == 0:    # 0 = never filled
            seed(db, Path(resource_dir) / "data" / "initial_data.json")
            db.execute("PRAGMA user_version = 1")


def seed(db, json_path):
    data = json.loads(Path(json_path).read_text(encoding="utf-8"))
    sources = {}
    for item in data["sources"]:
        key = item.pop("key")
        sources[key] = insert(db, "sources", {**item, "access_date": data["accessed"]})
    periods = {p["name"]: insert(db, "periods", p) for p in data["periods"]}
    categories = {name: insert(db, "categories", {"name": name}) for name in data["categories"]}

    for place in data["places"]:
        links = place.pop("sources")
        place["category_id"] = categories[place.pop("category")]
        place["period_id"] = periods[place.pop("period")]
        place_id = insert(db, "places", place)
        for key, claim in links:
            insert(db, "record_sources", {"source_id": sources[key], "place_id": place_id, "claim": claim})

    for event in data["events"]:
        key = event.pop("source")
        event["period_id"] = periods[event.pop("period")]
        event_id = insert(db, "events", event)
        insert(db, "record_sources", {"source_id": sources[key], "event_id": event_id, "claim": event["description"]})

    for story in data["stories"]:
        key = story.pop("source")
        story["category_id"] = categories[story.pop("category")]
        story["period_id"] = periods[story.pop("period")]
        row = db.execute("SELECT publisher, title FROM sources WHERE id = ?", (sources[key],)).fetchone()
        story["publication"] = f"{row['publisher']}: {row['title']}"
        story_id = insert(db, "oral_histories", story)
        insert(db, "record_sources", {"source_id": sources[key], "story_id": story_id,
                                      "claim": f"Account of {story['narrator']}."})


def sync_photos(db_path, photo_dir):
    """Register photographs saved by tools/download_images.py (listed in credits.json)."""
    credits = Path(photo_dir) / "credits.json"
    if not credits.exists():
        return 0
    added = 0
    with connect(db_path) as db:
        for photo in json.loads(credits.read_text(encoding="utf-8")):
            if not (Path(photo_dir) / photo["filename"]).exists():
                continue
            if db.execute("SELECT 1 FROM imported_photos WHERE filename = ?", (photo["filename"],)).fetchone():
                continue
            place = db.execute("SELECT id FROM places WHERE name = ?", (photo.pop("place", ""),)).fetchone()
            insert(db, "images", {**photo, "place_id": place["id"] if place else None})
            insert(db, "imported_photos", {"filename": photo["filename"]})
            added += 1
    return added
