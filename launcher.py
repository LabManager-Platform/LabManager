"""Windows entry point for the standalone LabManager executable."""
import os
from pathlib import Path
import sys
import threading
import webbrowser

def configure_runtime_paths():
    if not getattr(sys, "frozen", False):
        return
    root = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "LabManager"
    instance = Path(os.environ.get("LABMANAGER_INSTANCE_DIR", root / "instance")).expanduser().resolve()
    backups = Path(os.environ.get("LABMANAGER_BACKUP_DIR", root / "backups")).expanduser().resolve()
    instance.mkdir(parents=True, exist_ok=True)
    backups.mkdir(parents=True, exist_ok=True)
    os.environ["LABMANAGER_INSTANCE_DIR"] = str(instance)
    os.environ["LABMANAGER_BACKUP_DIR"] = str(backups)

def main():
    configure_runtime_paths()
    from app import app
    from scripts.db_utils import instance_lock
    if "--self-test" in sys.argv:
        print("LabManager executable self-test passed.")
        return 0
    url = "http://127.0.0.1:5000"
    print("LabManager is starting at " + url)
    print("Keep this window open. Press Ctrl+C to stop LabManager.")
    threading.Timer(1.5, lambda: webbrowser.open(url)).start()
    try:
        with instance_lock():
            app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\nLabManager stopped.")
    except OSError as error:
        print("Could not start the local web server: " + str(error), file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
