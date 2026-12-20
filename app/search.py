"""Offline search: every word typed must appear somewhere in the record."""
from app.queries import EVENT_SQL, PLACE_SQL, STORY_SQL, rows
from database.database import connect

# type: (base SQL, table alias, title column, short text column, columns to search)
SEARCHABLE = {
    "places": (PLACE_SQL, "p", "name", "introduction",
               ["p.name", "p.introduction", "p.background", "p.architecture", "p.significance",
                "p.facts", "p.location", "p.construction_date", "c.name", "pr.name"]),
    "stories": (STORY_SQL, "s", "title", "story",
                ["s.title", "s.story", "s.narrator", "s.location", "c.name", "pr.name", "s.publication"]),
    "events": (EVENT_SQL, "e", "title", "description",
               ["e.title", "e.description", "e.date_label", "pr.name"]),
}


def escape_like(word):
    """Stop % and _ typed by the user from acting as wildcards."""
    return word.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def search(db_path, text="", kind="", period_id=None, category_id=None, sort="relevance"):
    words = text.split()[:10]
    results = []
    with connect(db_path) as db:
        for name, (sql, alias, title, summary, columns) in SEARCHABLE.items():
            if kind and name != kind:
                continue
            if category_id and name == "events":   # timeline events have no category
                continue
            where, params = [], []
            for word in words:
                where.append("(" + " OR ".join(f"{c} LIKE ? ESCAPE '\\'" for c in columns) + ")")
                params += [f"%{escape_like(word)}%"] * len(columns)
            if period_id:
                where.append(f"{alias}.period_id = ?")
                params.append(period_id)
            if category_id:
                where.append(f"{alias}.category_id = ?")
                params.append(category_id)
            clause = " WHERE " + " AND ".join(where) if where else ""
            for row in rows(db, sql + clause, params):
                heading = row[title]
                score = sum(3 for w in words if w.lower() in heading.lower()) + len(words)
                results.append({"type": name, "id": row["id"], "title": heading,
                                "summary": row[summary][:180], "period": row.get("period"),
                                "category": row.get("category"), "score": score,
                                "created": row["created_at"]})
    if sort == "title":
        results.sort(key=lambda r: r["title"].lower())
    elif sort == "newest":
        results.sort(key=lambda r: (r["created"], r["id"]), reverse=True)
    else:
        results.sort(key=lambda r: (-r["score"], r["title"].lower()))
    return results
