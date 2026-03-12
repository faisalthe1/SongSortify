import importlib


def test_backend_app_index_route(monkeypatch, tmp_path):
    # Patch DB init before importing backend app module (it initializes DB on import).
    from database import db as dbmod

    monkeypatch.setattr(dbmod, "DB_FILE", str(tmp_path / "app_index.db"), raising=True)
    # Keep init_db working but ensure it uses the temp DB.
    dbmod.init_db()

    # Ensure importing `app` resolves to backend/app.py (conftest adds backend/ to sys.path).
    app_module = importlib.import_module("app")
    client = app_module.app.test_client()

    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}

