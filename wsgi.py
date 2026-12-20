"""WSGI entry point for production web hosting (Gunicorn: wsgi:app)."""
import os
from pathlib import Path

from app import create_app

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("LHR_DATA_DIR", str(PROJECT_DIR / "database")))

app = create_app(PROJECT_DIR, DATA_DIR)

if __name__ == "__main__":
    # Convenient local web mode: python wsgi.py
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", "5000")),
        debug=False,
    )
