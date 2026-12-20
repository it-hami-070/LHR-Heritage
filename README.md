<p align="center">
  <img src="assets/logo.svg" width="140" alt="LHR Heritage logo">
</p>

<h1 align="center">LHR Heritage</h1>

<p align="center"><b>A Local Heritage &amp; Oral History Archive</b><br><i>Preserving Lahore’s Past, One Story at a Time.</i></p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.12-blue" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Flask-web%20app-black" alt="Flask web app">
  <img src="https://img.shields.io/badge/licence-MIT-green" alt="MIT licence">
</p>

A Lahore heritage archive with historical places, a timeline, oral-history summaries, references, gallery, offline search and record-management features.

Student project by Muhammad Hamza Asif, BSIT, Superior University, Lahore.

![Home screen](docs/screenshots/home.png)

## Features

- 12 historical places, each linked to its sources
- Timeline with Documented / Approximate / Disputed labels
- Oral history archive: published first-person accounts (summarised) plus your own entries
- Offline search with filters and sorting
- Image gallery with creator and licence credits
- Add, edit and delete records in the local desktop version
- Flask web interface with JSON API and SQLite database

## Technology

Python 3.12, Flask, SQLite, HTML, CSS and JavaScript. The Windows desktop edition additionally uses pywebview and PyInstaller.

## Run as a web app locally

Install Python 3.12, then run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python wsgi.py
```

Open http://127.0.0.1:5000.

On macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python wsgi.py
```

## Deploy online

The repository includes `render.yaml` for deployment on Render. See [DEPLOYMENT.md](DEPLOYMENT.md) for setup, persistent storage and public read-only settings.

The hosted configuration is read-only for visitors by default. Do not enable public editing until authentication and authorization are implemented.

## Run the Windows desktop edition

1. Install Python 3.12 (tick *Add python.exe to PATH*).
2. Double-click `setup.bat`.
3. Double-click `download_photos.bat` (optional; requires internet).
4. Double-click `run.bat`.

Build the Windows program with `build_exe.bat`. The desktop setup installs `requirements-desktop.txt`, which includes pywebview and PyInstaller.

## Photographs

The repository ships without downloaded photographs because each one needs its own creator and licence credit. `tools/download_images.py` fetches freely licensed JPEGs from Wikimedia Commons and writes credits to `static/images/photos/credits.json`. Review every photograph and its credit before relying on it.

To fetch photographs from GitHub, open **Actions → Fetch photos → Run workflow**.

## Project structure

- `main.py` — Windows desktop launcher
- `wsgi.py` — web-server entry point
- `app/` — Flask routes, queries, search and validation
- `database/` — SQLite schema and database code
- `data/` — researched starting content
- `templates/`, `static/` — HTML, CSS, JavaScript and images
- `tools/` — helper scripts
- `tests/` — automated tests
- `docs/` — project documentation

## Credits and references

See [docs/SOURCE_REGISTER.md](docs/SOURCE_REGISTER.md). Photo credits appear inside the application.

## Licence

Code: MIT (see `LICENSE`). Photographs keep their own licences.
