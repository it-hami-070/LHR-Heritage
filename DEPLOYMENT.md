# Deploy LHR Heritage as a web application

The project includes a Flask web interface and a separate Windows desktop launcher.
For web hosting, use `wsgi.py` as the application entry point.

## Local web mode

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python wsgi.py
```

Open http://127.0.0.1:5000.

The desktop application remains available through `python main.py` after installing
`requirements-desktop.txt` (or by running `setup.bat`).

## Render deployment

1. Push this repository to GitHub.
2. Sign in to Render and choose **New > Blueprint**.
3. Connect the `LHR-Heritage` GitHub repository.
4. Render detects `render.yaml`; review the service and persistent disk settings.
5. Create the service and wait for the deployment to finish.
6. Open the `onrender.com` URL shown by Render.

The blueprint uses a persistent disk at `/var/data` for the SQLite database and
uploaded images. A persistent disk requires a paid Render instance. Do not remove
the disk if you need to keep the database between deployments.

## Public safety defaults

The hosted service sets `LHR_PUBLIC_READ_ONLY=1`. Visitors can browse and search
the archive, but anonymous record creation, editing, deletion and image uploads
are blocked. Do not set this to `0` on a public website unless proper login,
authorization and CSRF protection have first been implemented.

## Notes

- The existing Windows desktop executable workflow is separate from web hosting.
- GitHub Pages cannot run this Python/Flask backend.
- The photo-download workflow can be run manually from GitHub Actions after review.
- SQLite is suitable for this small single-instance project. If the project later
  needs multiple application instances or concurrent editors, migrate to PostgreSQL.
