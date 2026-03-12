class _FakeResponse:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload if payload is not None else {}

    def json(self):
        return self._payload


def _build_test_app():
    from flask import Flask
    from routes.spotify import spotify_bp

    app = Flask(__name__)
    app.register_blueprint(spotify_bp)
    return app


def test_spotify_module_functions_and_routes(monkeypatch, tmp_path):
    from database import db as dbmod
    from routes import spotify as spotify_mod

    # Temporary DB for all route tests
    monkeypatch.setattr(dbmod, "DB_FILE", str(tmp_path / "routes_test.db"), raising=True)
    dbmod.init_db()

    app = _build_test_app()
    client = app.test_client()

    # Direct function tests: _extract_token, _year_bucket, map_vibes, map_genres
    with app.test_request_context(headers={"Authorization": "Bearer abc"}):
        assert spotify_mod._extract_token() == "abc"
    with app.test_request_context(headers={}):
        assert spotify_mod._extract_token() is None

    assert spotify_mod._year_bucket(None) == "Unknown"
    assert spotify_mod._year_bucket(2024) == "2020s"
    assert spotify_mod._year_bucket(1999) == "1990s"

    vibes = spotify_mod.map_vibes(
        {"energy": 0.2, "valence": 0.1, "danceability": 0.8, "tempo": 130, "instrumentalness": 0.0, "acousticness": 0.0}
    )
    assert isinstance(vibes, list)

    assert "Hip-Hop" in spotify_mod.map_genres(["boom bap", "chicago drill"])
    assert spotify_mod.map_genres(["totally unknown genre"]) == []

    # Mock Spotify network calls for routes
    def fake_spotify_get(url, headers=None, params=None):
        # /me used by multiple endpoints
        if url == "https://api.spotify.com/v1/me":
            return _FakeResponse(
                200,
                {"id": "spotify_user_1", "display_name": "Tester", "email": "tester@example.com"},
            )

        # liked songs pagination
        if url == "https://api.spotify.com/v1/me/tracks":
            return _FakeResponse(
                200,
                {
                    "items": [
                        {
                            "track": {
                                "id": "t1",
                                "name": "Song One",
                                "artists": [{"name": "Artist A"}],
                                "album": {"name": "Album A", "release_date": "2003-01-01"},
                                "duration_ms": 180000,
                            }
                        }
                    ],
                    "next": "https://api.spotify.com/v1/me/tracks?page=2",
                },
            )

        if url == "https://api.spotify.com/v1/me/tracks?page=2":
            return _FakeResponse(
                200,
                {
                    "items": [
                        {
                            "track": {
                                "id": "t2",
                                "name": "Song Two",
                                "artists": [{"name": "Artist B"}],
                                "album": {"name": "Album B", "release_date": "2024-02-02"},
                                "duration_ms": 200000,
                            }
                        }
                    ],
                    "next": None,
                },
            )

        # audio features (batch)
        if url == "https://api.spotify.com/v1/audio-features":
            ids = (params or {}).get("ids", "")
            features = []
            for tid in ids.split(","):
                if tid:
                    features.append({"id": tid, "energy": 0.9, "valence": 0.8, "danceability": 0.8, "tempo": 128, "instrumentalness": 0.0, "acousticness": 0.0})
            return _FakeResponse(200, {"audio_features": features})

        # tracks (batch)
        if url == "https://api.spotify.com/v1/tracks":
            ids = (params or {}).get("ids", "").split(",")
            tracks = []
            # deterministic mapping to artist ids
            for tid in ids:
                if tid == "t1":
                    tracks.append({"id": "t1", "artists": [{"id": "a1"}]})
                elif tid == "t2":
                    tracks.append({"id": "t2", "artists": [{"id": "a2"}]})
            return _FakeResponse(200, {"tracks": tracks})

        # artists (batch)
        if url == "https://api.spotify.com/v1/artists":
            ids = (params or {}).get("ids", "").split(",")
            artists = []
            for aid in ids:
                if aid == "a1":
                    artists.append({"id": "a1", "genres": ["boom bap", "chicago drill"]})
                elif aid == "a2":
                    artists.append({"id": "a2", "genres": ["baroque pop"]})
            return _FakeResponse(200, {"artists": artists})

        return _FakeResponse(404, {"error": "unhandled url", "url": url})

    monkeypatch.setattr(spotify_mod.requests, "get", fake_spotify_get, raising=True)

    # Route: /spotify/liked-songs (covers get_liked_songs + DB write)
    resp = client.get("/spotify/liked-songs", headers={"Authorization": "Bearer token"})
    assert resp.status_code == 200
    payload = resp.get_json()
    assert payload["total"] == 2

    user = dbmod.get_user_by_spotify_id("spotify_user_1")
    assert user is not None
    liked_rows = dbmod.get_liked_songs(user[0])
    assert len(liked_rows) == 2

    # Route: /spotify/tag-songs (covers tag_songs + map_vibes + map_genres + DB genre linking)
    resp2 = client.get("/spotify/tag-songs", headers={"Authorization": "Bearer token"})
    assert resp2.status_code == 200
    assert resp2.get_json()["status"] == "done"

    # Route: /spotify/sort/preview (covers sort_preview)
    body = {"selected_options": {"Year": ["2000s"], "Artist": ["Artist A"]}}
    resp3 = client.post(
        "/spotify/sort/preview",
        data=__import__("json").dumps(body),
        content_type="application/json",
        headers={"Authorization": "Bearer token"},
    )
    assert resp3.status_code == 200
    payload3 = resp3.get_json()
    assert payload3["status"] == "ok"
