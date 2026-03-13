import json  # Import the built-in json module for serializing/deserializing JSON data


class FakeResponse:  # Define a fake HTTP response class to simulate `requests.get` without real network calls
    # Small fake `requests.get` response object used to avoid real network calls.
    def __init__(self, status_code=200, payload=None):  # Constructor accepts a status code and optional payload dict
        self.status_code = status_code  # Store the HTTP status code (e.g. 200, 404) as an instance attribute
        self._payload = payload if payload is not None else {}  # Store the payload, defaulting to an empty dict if none provided

    def json(self):  # Mimic the `.json()` method that real `requests` responses expose
        return self._payload  # Return the stored payload dict so callers can treat this like a real response


def build_test_app():  # Factory function that constructs a minimal Flask app wired up with our blueprints
    # Build a minimal Flask app that registers your blueprints so we can call endpoints.
    from flask import Flask  # Import Flask so we can create an app instance
    from routes.spotify import spotify_bp  # Import the Spotify blueprint which registers all /spotify/* routes
    from routes.lastfm import lastfm_bp  # Import the Last.fm blueprint which registers all /lastfm/* routes

    app = Flask(__name__)  # Instantiate the Flask app using this file's module name
    app.register_blueprint(spotify_bp)  # Attach the Spotify blueprint (and its routes) to the app
    app.register_blueprint(lastfm_bp)  # Attach the Last.fm blueprint (and its routes) to the app
    return app  # Return the fully configured app so tests can create a test client from it


def test_backend_routes_and_helpers(monkeypatch, tmp_path):  # Main test function; pytest injects `monkeypatch` and `tmp_path` fixtures automatically
    """
    Test: cover the main backend endpoints and helper functions without hitting
    real Spotify/Last.fm.

    What this test verifies:
    - Helper functions in `routes/spotify.py` behave as expected.
    - `/spotify/liked-songs` can sync mocked liked songs into the DB.
    - `/spotify/tag-songs` can tag songs (genre/vibe) using mocked API calls.
    - `/spotify/sort/preview` returns grouped output for selected filters.
    - `/lastfm/tags` returns a mocked payload.
    """
    from database import db as dbmod  # Import our database module so we can swap its DB file path
    from routes import spotify as spotify_mod  # Import the Spotify routes module so we can patch its `requests` calls
    from routes import lastfm as lastfm_mod  # Import the Last.fm routes module so we can patch its `requests` calls

    # Temp DB
    monkeypatch.setattr(dbmod, "DB_FILE", str(tmp_path / "routes_test.db"), raising=True)  # Redirect the DB to a temp file so tests never touch the real database
    dbmod.init_db()  # Initialize the temp database schema (creates tables etc.)

    app = build_test_app()  # Build the test Flask app with both blueprints registered
    client = app.test_client()  # Create a test client we can use to fire fake HTTP requests against the app

    # -----------------------------------------------------------------------
    # Helper function coverage: _extract_token + _year_bucket + map_genres + map_vibes
    with app.test_request_context(headers={"Authorization": "Bearer abc"}):  # Push a fake request context that carries an Authorization header
        assert spotify_mod._extract_token() == "abc"  # Verify that `_extract_token` correctly strips the "Bearer " prefix and returns the raw token
    with app.test_request_context(headers={}):  # Push a fake request context with no Authorization header present
        assert spotify_mod._extract_token() is None  # Verify that `_extract_token` returns None when there is no token

    assert spotify_mod._year_bucket(None) == "Unknown"  # A missing release year should map to the "Unknown" bucket
    assert spotify_mod._year_bucket(2024) == "2020s"  # The year 2024 should map to the "2020s" decade bucket
    assert "Hip-Hop" in spotify_mod.map_genres(["boom bap", "chicago drill"])  # Both "boom bap" and "chicago drill" should resolve to the "Hip-Hop" genre label

    vibes = spotify_mod.map_vibes({"energy": 0.2, "valence": 0.1, "danceability": 0.8, "tempo": 130})  # Call `map_vibes` with a set of audio feature values to derive vibe labels
    assert isinstance(vibes, list)  # The result must always be a list (even if empty), never None or another type

    # Mock all outbound HTTP in one place
    def fake_get(url, headers=None, params=None):  # Define a single replacement for `requests.get` that handles every URL the app calls
        # This function replaces `requests.get` inside the route modules.
        # We return predictable responses based on the URL being requested.
        # Spotify /me
        if url == "https://api.spotify.com/v1/me":  # Check if the app is requesting the current user's Spotify profile
            return FakeResponse(200, {"id": "spotify_user_1", "display_name": "Tester", "email": "tester@example.com"})  # Return a hardcoded user profile so the route can identify the user

        # Liked songs pagination
        if url == "https://api.spotify.com/v1/me/tracks":  # Check if the app is fetching the user's liked/saved tracks
            return FakeResponse(  # Return a single-page response with one fake track and no next-page URL
                200,
                {
                    "items": [  # The `items` array holds the list of saved track objects
                        {
                            "track": {  # Each item wraps a `track` object with metadata
                                "id": "t1",  # Unique Spotify track ID used as the primary key in our DB
                                "name": "Song One",  # Human-readable track title
                                "artists": [{"name": "Artist A"}],  # List of artist objects; we use the first artist's name
                                "album": {"name": "Album A", "release_date": "2003-01-01"},  # Album name and release date used for year-bucketing
                                "duration_ms": 180000,  # Track length in milliseconds (180 000 ms = 3 minutes)
                            }
                        }
                    ],
                    "next": None,  # `None` signals the last page so the sync loop stops after this response
                },
            )

        # Audio features
        if url == "https://api.spotify.com/v1/audio-features":  # Check if the app is fetching audio analysis data for a batch of tracks
            ids = (params or {}).get("ids", "")  # Extract the comma-separated list of track IDs from the query params
            features = [{"id": tid, "energy": 0.9, "valence": 0.8, "danceability": 0.8, "tempo": 128} for tid in ids.split(",") if tid]  # Build one fake feature dict per track ID with fixed high-energy values
            return FakeResponse(200, {"audio_features": features})  # Wrap the feature list in the same shape Spotify's API returns

        # Tracks -> artist ids
        if url == "https://api.spotify.com/v1/tracks":  # Check if the app is resolving track IDs to full track objects (to get artist IDs)
            return FakeResponse(200, {"tracks": [{"id": "t1", "artists": [{"id": "a1"}]}]})  # Return track "t1" linked to artist "a1" so the genre lookup can proceed

        # Artists -> genres
        if url == "https://api.spotify.com/v1/artists":  # Check if the app is fetching artist objects to read their genre tags
            return FakeResponse(200, {"artists": [{"id": "a1", "genres": ["boom bap"]}]})  # Return artist "a1" tagged with "boom bap" which should map to "Hip-Hop"

        # Last.fm tags
        if url == "http://ws.audioscrobbler.com/2.0/":  # Check if the app is calling the Last.fm API for track tags
            return FakeResponse(200, {"toptags": {"tag": [{"name": "chill"}]}})  # Return a single "chill" tag so the /lastfm/tags endpoint has data to return

        return FakeResponse(404, {"error": "unhandled url", "url": url})  # Any URL not matched above is unexpected; return 404 so the test fails loudly

    monkeypatch.setattr(spotify_mod.requests, "get", fake_get, raising=True)  # Replace `requests.get` inside the Spotify module with our fake so no real HTTP calls are made
    monkeypatch.setattr(lastfm_mod.requests, "get", fake_get, raising=True)  # Replace `requests.get` inside the Last.fm module with the same fake
    monkeypatch.setenv("LASTFM_API_KEY", "fake_key")  # Set a dummy Last.fm API key so the route doesn't fail on a missing env var

    # Endpoint: /spotify/liked-songs
    resp = client.get("/spotify/liked-songs", headers={"Authorization": "Bearer token"})  # Hit the liked-songs sync endpoint with a fake Bearer token
    assert resp.status_code == 200  # The endpoint must return HTTP 200 to indicate a successful sync
    assert resp.get_json()["total"] == 1  # Exactly one song was returned by our fake so the DB should report a total of 1

    # Endpoint: /spotify/tag-songs
    resp2 = client.get("/spotify/tag-songs", headers={"Authorization": "Bearer token"})  # Hit the tag-songs endpoint which enriches stored songs with genre/vibe data
    assert resp2.status_code == 200  # Must return HTTP 200 to indicate all songs were tagged without error
    assert resp2.get_json()["status"] == "done"  # The response body must confirm tagging completed with the "done" status

    # Endpoint: /spotify/sort/preview
    body = {"selected_options": {"Year": ["2000s"], "Artist": ["Artist A"]}}  # Build a filter payload: show songs from the 2000s by "Artist A"
    resp3 = client.post(  # POST the filter criteria to the preview endpoint
        "/spotify/sort/preview",  # URL for the sort/preview route
        data=json.dumps(body),  # Serialize the filter body to a JSON string
        content_type="application/json",  # Tell Flask to parse the body as JSON
        headers={"Authorization": "Bearer token"},  # Include the fake auth token so the route can identify the user
    )
    assert resp3.status_code == 200  # The endpoint must return HTTP 200 for a valid filter request
    assert resp3.get_json()["status"] == "ok"  # The response body must confirm the preview was generated successfully

    # Endpoint: /lastfm/tags
    resp4 = client.get("/lastfm/tags?artist=Artist%20A&track=Song%20One")  # Fetch Last.fm tags for "Artist A – Song One" via URL-encoded query params
    assert resp4.status_code == 200  # Must return HTTP 200 indicating the tag lookup succeeded
    assert resp4.get_json()["toptags"]["tag"][0]["name"] == "chill"  # The first tag in the response must be "chill" as returned by our fake Last.fm handler


def test_backend_app_index(monkeypatch, tmp_path):  # Second test function; verifies the root health-check route in `backend/app.py`
    """
    Test: cover `backend/app.py` `index()` route (GET /).
    This makes sure the Flask app boots and returns the expected health payload.
    """
    import importlib  # Import `importlib` so we can dynamically load `backend/app.py` as a module
    from database import db as dbmod  # Import the database module again so we can redirect its DB path

    monkeypatch.setattr(dbmod, "DB_FILE", str(tmp_path / "app_index.db"), raising=True)  # Point the DB at a fresh temp file isolated from other tests
    dbmod.init_db()  # Initialize the temp database so `app.py` doesn't error on startup

    app_module = importlib.import_module("app")  # Dynamically import `backend/app.py` as a module (avoids hardcoded import at the top of the file)
    client = app_module.app.test_client()  # Grab the Flask app object from the module and create a test client
    resp = client.get("/")  # Send a GET request to the root route which serves as a health check
    assert resp.status_code == 200  # The health-check route must return HTTP 200
    assert resp.get_json() == {"status": "ok"}  # The response body must be exactly `{"status": "ok"}` and nothing else
