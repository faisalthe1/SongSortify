import json   # Used to serialize filter dicts when creating run history records
import time   # Used to force a 1-second gap between run inserts for ordering tests



# _init_temp_db

# Shared setup helper called at the top of every test.  It redirects the
# database module's DB_FILE path to a fresh temporary file so each test runs
# against its own isolated SQLite database and never touches the real one.
def _init_temp_db(monkeypatch, tmp_path):
    # Helper: create a fresh temporary SQLite database for each test.
    # This keeps tests isolated and prevents touching your real `song_sortify.db`.
    from database import db as dbmod  # Import the database helper module

    # Point DB_FILE at a temp location so we don't touch the real DB.
    # `raising=True` makes monkeypatch fail if DB_FILE doesn't exist on the
    # module, which guards against silent typos.
    monkeypatch.setattr(dbmod, "DB_FILE", str(tmp_path / "test_song_sortify.db"), raising=True)
    dbmod.init_db()   # Run CREATE TABLE IF NOT EXISTS statements on the temp DB
    return dbmod      # Return the patched module so tests can call its functions



# _create_user

# Thin convenience wrapper that inserts a test user and returns the new row id.
# Centralising the user creation here avoids copy-pasting the same call in
# every test that needs a user.
def _create_user(dbmod):
    # Helper: create a single user record used by multiple tests.
    return dbmod.create_user("spotify_abc", "Test User", "test@example.com")
    # Returns the integer primary-key id of the newly created users row.



# test_db_init_and_connection

# Smoke test: verifies that init_db() runs without error, get_connection()
# returns a usable SQLite connection, and a trivial query works.
def test_db_init_and_connection(monkeypatch, tmp_path):
    # Test: database initializes and we can run a trivial SQL query.
    dbmod = _init_temp_db(monkeypatch, tmp_path)
    with dbmod.get_connection() as conn:
        # `SELECT 1` is the simplest possible query; if it returns 1 the
        # connection is alive and the database engine is working.
        assert conn.execute("SELECT 1").fetchone()[0] == 1



# test_users

# Tests the user CRUD path: create a user then retrieve the same row via two
# different lookup methods (by internal id and by the Spotify user id string).
def test_users(monkeypatch, tmp_path):
    # Test: user CRUD basics (create, lookup by id, lookup by spotify_id).
    dbmod = _init_temp_db(monkeypatch, tmp_path)
    user_id = _create_user(dbmod)  # Insert the test user and capture its row id

    # get_user_by_id returns a tuple where index 0 is the primary key id.
    assert dbmod.get_user_by_id(user_id)[0] == user_id

    # get_user_by_spotify_id looks up by the external Spotify id string ("spotify_abc")
    # and should resolve to the same internal user_id.
    assert dbmod.get_user_by_spotify_id("spotify_abc")[0] == user_id



# test_tokens

# Tests that OAuth tokens (access token, refresh token, expiry) can be saved
# to the database and retrieved for a given user.
def test_tokens(monkeypatch, tmp_path):
    # Test: token save and retrieve for a user.
    dbmod = _init_temp_db(monkeypatch, tmp_path)
    user_id = _create_user(dbmod)

    # save_tokens stores the Spotify OAuth credentials associated with this user.
    dbmod.save_tokens(user_id, "access123", "refresh123", "2099-01-01T00:00:00Z")

    tokens = dbmod.get_tokens(user_id)  # Read them back from the DB
    assert tokens is not None     # A row must exist (not None / empty result)
    assert tokens[1] == user_id   # Index 1 of the tokens row is the user_id FK



# test_liked_songs_add_get_delete

# Tests the full lifecycle of the liked_songs table for a user:
# insert two songs, verify both are present, then delete all and verify empty.
def test_liked_songs_add_get_delete(monkeypatch, tmp_path):
    # Test: liked songs insert, read, then delete-all for a user.
    dbmod = _init_temp_db(monkeypatch, tmp_path)
    user_id = _create_user(dbmod)

    # Insert two distinct songs for this user.
    # Arguments: user_id, spotify_track_id, name, artist, album, year, duration_ms
    dbmod.add_liked_song(user_id, "track_1", "Song 1", "Artist 1", "Album 1", 2003, 180000)
    dbmod.add_liked_song(user_id, "track_2", "Song 2", "Artist 2", "Album 2", 2024, 200000)

    # Both songs should be retrievable via get_liked_songs.
    assert len(dbmod.get_liked_songs(user_id)) == 2

    # delete_user_liked_songs wipes all liked songs for the user (used before a re-sync).
    dbmod.delete_user_liked_songs(user_id)

    # After deletion the list should be empty, not raise an error.
    assert dbmod.get_liked_songs(user_id) == []



# test_genres_and_song_genres

# Tests genre management: get_or_create_genre must be idempotent (calling it
# twice with the same name returns the same id), and add_song_genre must link
# a liked_songs row to a genre row without error.
def test_genres_and_song_genres(monkeypatch, tmp_path):
    # Test: genre de-duplication and linking a song row to a genre row.
    dbmod = _init_temp_db(monkeypatch, tmp_path)
    user_id = _create_user(dbmod)

    # Insert one song so we have a liked_songs row to link genres to.
    dbmod.add_liked_song(user_id, "track_3", "Song 3", "Artist 3", "Album 3", 1999, 210000)

    # get_liked_songs returns a list of tuples; index 0 of each tuple is the
    # internal primary key id of the liked_songs row.
    song_row_id = dbmod.get_liked_songs(user_id)[0][0]  # liked_songs.id

    # get_or_create_genre: first call inserts "Hip-Hop" and returns its id.
    g1 = dbmod.get_or_create_genre("Hip-Hop", "genre")
    # Second call with the same name must return the existing id (no duplicate row).
    g2 = dbmod.get_or_create_genre("Hip-Hop", "genre")
    assert g1 == g2  # Both calls should yield the same genre id

    # add_song_genre creates the many-to-many link between the song and the genre.
    dbmod.add_song_genre(song_row_id, g1)



# test_get_user_artists

# Tests that get_user_artists correctly aggregates artist info from liked songs.
# An artist_image URL is supplied to confirm the field is stored and returned.
def test_get_user_artists(monkeypatch, tmp_path):
    # Test: aggregate artists from liked songs (used for the Artist tab UI).
    # We include an artist_image URL so the UI can show an image when available.
    dbmod = _init_temp_db(monkeypatch, tmp_path)
    user_id = _create_user(dbmod)

    # add_liked_song supports optional keyword arguments for extra metadata.
    # artist_id: Spotify's artist identifier (used for fetching artist images).
    # artist_image: CDN URL for the artist's profile photo.
    dbmod.add_liked_song(
        user_id,
        "track_4",
        "Song 4",
        "Artist 4",
        "Album 4",
        2024,
        180000,
        artist_id="artist_spotify_4",
        artist_image="https://example.com/image.png",
    )

    # get_user_artists returns a list of dicts, one per unique artist.
    # min_count=1 means include artists with at least 1 liked song.
    artists = dbmod.get_user_artists(user_id, min_count=1)
    assert isinstance(artists, list)          # Must be a list
    assert artists[0]["name"] == "Artist 4"   # The inserted artist should appear



# test_playlists

# Tests the playlist table: create a playlist, add a song to it, then verify
# both the playlist row and the song-playlist link are retrievable.
def test_playlists(monkeypatch, tmp_path):
    # Test: playlist row creation and linking songs to a playlist in the DB.
    dbmod = _init_temp_db(monkeypatch, tmp_path)
    user_id = _create_user(dbmod)

    # We need a liked_songs row to add to the playlist.
    dbmod.add_liked_song(user_id, "track_5", "Song 5", "Artist 5", "Album 5", 2008, 200000)
    song_row_id = dbmod.get_liked_songs(user_id)[0][0]  # liked_songs.id

    # create_playlist inserts a playlists row and returns its id.
    # Arguments: user_id, spotify_playlist_id, display_name, category_label
    playlist_id = dbmod.create_playlist(user_id, "spotify_pl_1", "My Mix", "Genre")

    # add_playlist_song creates the link between a playlist and a song row.
    dbmod.add_playlist_song(playlist_id, song_row_id)

    # Verify one playlist exists for this user.
    assert len(dbmod.get_playlists(user_id)) == 1

    # Verify the song is listed under the playlist.
    assert len(dbmod.get_playlist_songs(playlist_id)) == 1



# test_runs

# Tests the run history table used to record each time a user generates
# playlists.  Verifies that create_run inserts a row and get_latest_run
# always returns the most recently created run.
def test_runs(monkeypatch, tmp_path):
    # Test: run history insert + latest-run retrieval.
    dbmod = _init_temp_db(monkeypatch, tmp_path)
    user_id = _create_user(dbmod)

    # Create the first run.  The filter_config is stored as a JSON string so we
    # serialize the dict with json.dumps.  The trailing two `1`s are typically
    # flags/counts (e.g. num_playlists, num_songs — exact semantics are in db.py).
    run_id_1 = dbmod.create_run(user_id, json.dumps({"Year": ["2000s"]}), 1, 1)

    # get_latest_run returns the most recent run; its first element is the run id.
    assert dbmod.get_latest_run(user_id)[0] == run_id_1

    # SQLite created_at is second-resolution; ensure ordering differs.
    # Without this sleep both inserts might land in the same second and the
    # "latest" ordering would be ambiguous.
    time.sleep(1.05)

    # Create a second run with different filter criteria.
    run_id_2 = dbmod.create_run(user_id, json.dumps({"Artist": ["Artist 3"]}), 1, 1)

    # get_latest_run must now return the newer run, not the first one.
    assert dbmod.get_latest_run(user_id)[0] == run_id_2
