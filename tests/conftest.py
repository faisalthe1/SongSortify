import sys  # Import the `sys` module so we can inspect and modify Python's module search path at runtime
from pathlib import Path  # Import `Path` for cross-platform, object-oriented filesystem path manipulation
 
PROJECT_ROOT = Path(__file__).resolve().parents[1]  # Walk one directory up from this file to find the repo root (e.g. /repo), resolving any symlinks along the way
BACKEND_DIR = PROJECT_ROOT / "backend"  # Construct the absolute path to the `backend/` folder where `app.py`, `routes/`, and `database/` all live
 
# Make these imports work in tests:
# - `from database import db`
# - `from routes import spotify` (backend/routes/*.py)
for p in (str(PROJECT_ROOT), str(BACKEND_DIR)):  # Iterate over both paths we need on sys.path: the project root and the backend directory
    if p not in sys.path:  # Only add the path if it isn't already present, preventing duplicate entries that slow down imports
        sys.path.insert(0, p)  # Prepend the path so our local modules are found before any globally installed packages with the same name
 

