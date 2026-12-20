"""Creates the Flask web application and its routes (web addresses)."""
import os
import sqlite3
import uuid
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request, send_from_directory
from PIL import Image

from app import queries
from app.entities import ENTITIES
from app.search import search
from app.validation import validate
from database import database

MAX_UPLOAD = 8 * 1024 * 1024  # 8 MB


def create_app(resource_dir, data_dir):
    """resource_dir: read-only program files. data_dir: database and user uploads."""
    resource_dir, data_dir = Path(resource_dir), Path(data_dir)
    db_path = data_dir / "heritage.db"
    uploads = data_dir / "uploads"
    photos = resource_dir / "static" / "images" / "photos"
    uploads.mkdir(parents=True, exist_ok=True)
    database.initialise(db_path, resource_dir)
    database.sync_photos(db_path, photos)

    app = Flask(__name__, template_folder=str(resource_dir / "templates"),
                static_folder=str(resource_dir / "static"))
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD
    app.config["DB_PATH"] = db_path
    app.json.sort_keys = False          # keep our own order in menus and statistics

    # Public hosting is read-only by default. This prevents anonymous visitors from
    # creating, editing, deleting records or uploading files. Set LHR_PUBLIC_READ_ONLY=0
    # only when deploying behind proper authentication and administrative access control.
    app.config["PUBLIC_READ_ONLY"] = os.environ.get("LHR_PUBLIC_READ_ONLY", "0").strip().lower() in {
        "1", "true", "yes", "on"
    }

    @app.before_request
    def protect():
        if request.method in ("POST", "PUT", "DELETE"):
            if app.config["PUBLIC_READ_ONLY"]:
                abort(403)
            # The local interface sends this marker for its own write requests.
            if request.headers.get("X-LHR") != "1":
                abort(403)

    @app.get("/")
    def home():
        return render_template("index.html")

    @app.get("/media/<path:name>")
    def media(name):
        folder = uploads if (uploads / name).is_file() else photos
        return send_from_directory(folder, name)

    @app.get("/api/meta")
    def meta():
        with database.connect(db_path) as db:
            refs = {key: queries.rows(db, f"SELECT id, {e['title']} AS label FROM {e['table']} ORDER BY "
                                      + ("sort_order" if key == "periods" else "label"))
                    for key, e in ENTITIES.items() if key in ("periods", "categories", "places",
                                                              "stories", "events", "sources")}
        return jsonify(entities=ENTITIES, refs=refs)

    @app.get("/api/dashboard")
    def dashboard():
        return jsonify(queries.dashboard(db_path))

    @app.get("/api/places")
    def places():
        with database.connect(db_path) as db:
            return jsonify(queries.rows(db, queries.PLACE_SQL + " ORDER BY p.id"))

    @app.get("/api/stories")
    def stories():
        with database.connect(db_path) as db:
            return jsonify(queries.rows(db, queries.STORY_SQL + " ORDER BY s.created_at DESC, s.id"))

    @app.get("/api/timeline")
    def timeline():
        with database.connect(db_path) as db:
            periods = queries.rows(db, "SELECT * FROM periods ORDER BY sort_order")
            for period in periods:
                period["events"] = queries.rows(
                    db, "SELECT * FROM events WHERE period_id = ? ORDER BY sort_year", (period["id"],))
        return jsonify(periods)

    @app.get("/api/gallery")
    def gallery():
        with database.connect(db_path) as db:
            return jsonify(queries.rows(db, "SELECT * FROM images ORDER BY gallery_section, id"))

    @app.get("/api/references")
    def references():
        return jsonify(queries.references(db_path))

    @app.get("/api/detail/<any(places,stories,events):kind>/<int:record_id>")
    def detail(kind, record_id):
        record = queries.detail(db_path, kind, record_id)
        return jsonify(record) if record else (jsonify(message="Record not found."), 404)

    @app.get("/api/search")
    def run_search():
        a = request.args
        return jsonify(search(db_path, a.get("q", "")[:200], a.get("type", ""),
                              a.get("period", type=int), a.get("category", type=int),
                              a.get("sort", "relevance")))

    def entity_or_404(key):
        if key not in ENTITIES:
            abort(404)
        return ENTITIES[key]

    @app.get("/api/records/<key>")
    def list_records(key):
        entity = entity_or_404(key)
        with database.connect(db_path) as db:
            return jsonify(queries.rows(db, f"SELECT * FROM {entity['table']} ORDER BY id DESC"))

    def save(key, record_id=None):
        entity = entity_or_404(key)
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(message="No data received."), 400
        values, errors = validate(entity, body)
        if key == "links" and not any(values.get(n) for n in ("place_id", "story_id", "event_id")):
            errors["place_id"] = "Choose a place, story or event that this source supports."
        if key == "images" and values.get("filename"):
            name = values["filename"]
            if Path(name).name != name or not ((uploads / name).is_file() or (photos / name).is_file()):
                errors["filename"] = "Please choose an image file."
        if errors:
            return jsonify(message="Please correct the highlighted fields.", errors=errors), 400
        try:
            with database.connect(db_path) as db:
                if record_id is None:
                    record_id = database.insert(db, entity["table"], values)
                    status = 201
                else:
                    sets = ", ".join(f"{column} = ?" for column in values)
                    cursor = db.execute(f"UPDATE {entity['table']} SET {sets} WHERE id = ?",
                                        [*values.values(), record_id])
                    if cursor.rowcount == 0:
                        return jsonify(message="Record not found."), 404
                    status = 200
        except sqlite3.IntegrityError:
            return jsonify(message="That name already exists, or a linked record is missing."), 400
        return jsonify(id=record_id, message="Saved successfully."), status

    @app.post("/api/records/<key>")
    def create_record(key):
        return save(key)

    @app.put("/api/records/<key>/<int:record_id>")
    def update_record(key, record_id):
        return save(key, record_id)

    @app.delete("/api/records/<key>/<int:record_id>")
    def delete_record(key, record_id):
        entity = entity_or_404(key)
        with database.connect(db_path) as db:
            cursor = db.execute(f"DELETE FROM {entity['table']} WHERE id = ?", (record_id,))
        if cursor.rowcount == 0:
            return jsonify(message="Record not found."), 404
        return jsonify(message="Record deleted.")

    @app.post("/api/upload")
    def upload():
        file = request.files.get("file")
        if not file:
            return jsonify(message="Choose a file first."), 400
        try:
            picture = Image.open(file.stream)
            extension = {"JPEG": ".jpg", "PNG": ".png"}[picture.format]
            picture.verify()                       # is it really a picture?
        except Exception:
            return jsonify(message="Only valid JPG or PNG pictures are allowed."), 400
        name = uuid.uuid4().hex + extension
        file.stream.seek(0)
        file.save(uploads / name)
        return jsonify(filename=name), 201

    @app.errorhandler(413)
    def too_large(_error):
        return jsonify(message="The picture must be smaller than 8 MB."), 413

    return app
