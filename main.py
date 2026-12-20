"""LHR Heritage - start the program with:  python main.py"""
import logging
import os
import shutil
import sys
import threading
import webbrowser
from pathlib import Path

from werkzeug.serving import make_server

from app import create_app

TITLE = "LHR Heritage"


def resource_dir():
    """Where the program's own files are. PyInstaller unpacks them to sys._MEIPASS."""
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))


def data_dir():
    """Where the database is saved. The installed .exe uses your user folder,
    so your records survive when you replace the program with a new version."""
    if getattr(sys, "frozen", False):
        base = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
        folder, old = base / "LHRHeritage", base / "LahoreHeritageVoices"   # old = name before the rename
        if not folder.exists() and old.exists():                            # keep earlier records
            shutil.copytree(old, folder)
        return folder
    return Path(__file__).resolve().parent / "database"


def show_message(text):
    from tkinter import Tk, messagebox
    root = Tk()
    root.withdraw()
    messagebox.showinfo(TITLE, text)
    root.destroy()


def main():
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    app = create_app(resource_dir(), data_dir())
    server = make_server("127.0.0.1", 0, app, threaded=True)  # 0 = any free port
    url = f"http://127.0.0.1:{server.server_port}/"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        if "--browser" in sys.argv:
            raise RuntimeError("browser mode requested")
        import webview                       # desktop window (pywebview)
        webview.create_window(TITLE, url, width=1280, height=800, min_size=(900, 600))
        webview.start()                      # returns when the window is closed
    except Exception as error:               # no window available: use the web browser
        logging.warning("Opening in the web browser instead: %s", error)
        webbrowser.open(url)
        show_message("The archive is open in your web browser.\nClick OK when you want to close it.")
    server.shutdown()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        show_message(f"The program could not start:\n{error}")
        raise
