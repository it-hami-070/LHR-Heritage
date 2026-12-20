"""Read-only questions we ask the database (lists, details, search)."""
from database.database import connect

PLACE_SQL = """SELECT p.*, c.name AS category, pr.name AS period,
    (SELECT filename FROM images WHERE place_id = p.id ORDER BY id LIMIT 1) AS photo
    FROM places p LEFT JOIN categories c ON c.id = p.category_id
    LEFT JOIN periods pr ON pr.id = p.period_id"""
STORY_SQL = """SELECT s.*, c.name AS category, pr.name AS period FROM oral_histories s
    LEFT JOIN categories c ON c.id = s.category_id LEFT JOIN periods pr ON pr.id = s.period_id"""
EVENT_SQL = """SELECT e.*, pr.name AS period FROM events e
    LEFT JOIN periods pr ON pr.id = e.period_id"""


def rows(db, sql, params=()):
    return [dict(row) for row in db.execute(sql, params)]


def dashboard(db_path):
    with connect(db_path) as db:
        count = lambda table: db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        recent = rows(db, """
            SELECT 'places' AS type, id, name AS title, created_at FROM places
            UNION ALL SELECT 'stories', id, title, created_at FROM oral_histories
            UNION ALL SELECT 'events', id, title, created_at FROM events
            ORDER BY created_at DESC, id DESC LIMIT 6""")
        return {
            "stats": {"Landmarks": count("places"), "Historical records": count("events"),
                      "Oral histories": count("oral_histories"), "Sources": count("sources")},
            "featured": rows(db, PLACE_SQL + " ORDER BY p.id LIMIT 4"),
            "recent": recent,
        }


def sources_for(db, column, record_id):
    return rows(db, f"""SELECT s.title, s.publisher, s.url, s.access_date, l.claim
        FROM record_sources l JOIN sources s ON s.id = l.source_id WHERE l.{column} = ?""", (record_id,))


def detail(db_path, kind, record_id):
    sql, alias, column = {"places": (PLACE_SQL, "p", "place_id"),
                          "stories": (STORY_SQL, "s", "story_id"),
                          "events": (EVENT_SQL, "e", "event_id")}[kind]
    with connect(db_path) as db:
        found = rows(db, f"{sql} WHERE {alias}.id = ?", (record_id,))
        if not found:
            return None
        record = found[0]
        record["sources"] = sources_for(db, column, record_id)
        if kind == "places":
            record["images"] = rows(db, "SELECT * FROM images WHERE place_id = ?", (record_id,))
        return record


def references(db_path):
    with connect(db_path) as db:
        result = rows(db, "SELECT * FROM sources ORDER BY publisher, title")
        for source in result:
            source["claims"] = rows(db, """SELECT l.claim, COALESCE(p.name, s.title, e.title) AS record
                FROM record_sources l LEFT JOIN places p ON p.id = l.place_id
                LEFT JOIN oral_histories s ON s.id = l.story_id LEFT JOIN events e ON e.id = l.event_id
                WHERE l.source_id = ?""", (source["id"],))
        return result
