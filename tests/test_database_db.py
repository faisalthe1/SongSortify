import json
import time


def test_database_db_all_functions(monkeypatch, tmp_path):
    # Import after sys.path is set by conftest.py
    from database import db as dbmod

    # Use a temporary DB file for tests
    test_db_file = tmp_path / "test_song_sortify.db"
    monkeypatch.setattr(dbmod, "DB_FILE", str(test_db_file), raising=True)

    # init_db / get_connection
    dbmod.init_db()
    with dbmod.get_connection() as conn:
        assert conn.execute("SELECT 1").fetchone()[0] == 1

    # create_user / get_user_by_id / get_user_by_spotify_id
    user_id = dbmod.create_user("spotify_abc", "Test User", "test@example.com")
    user_by_id = dbmod.get_user_by_id(user_id)
    assert user_by_id[0] == user_id
    user_by_spotify = dbmod.get_user_by_spotify_id("spotify_abc")
    assert user_by_spotify[0] == user_id

    # save_tokens / get_tokens
    dbmod.save_tokens(user_id, "access123", "refresh123", "2099-01-01T00:00:00Z")
    tokens = dbmod.get_tokens(user_id)
    assert tokens is not None
    assert tokens[1] == user_id
    assert tokens[2] == "access123"

    # add_liked_song / get_liked_songs / delete_user_liked_songs
    dbmod.add_liked_song(user_id, "track_1", "Song 1", "Artist 1", "Album 1", 2003, 180000)
    dbmod.add_liked_song(user_id, "track_2", "Song 2", "Artist 2", "Album 2", 2024, 200000)
    liked = dbmod.get_liked_songs(user_id)
    assert len(liked) == 2
    dbmod.delete_user_liked_songs(user_id)
    liked_after_delete = dbmod.get_liked_songs(user_id)
    assert liked_after_delete == []

    # get_or_create_genre / add_song_genre
    # Re-add one song so we can link genres
    dbmod.add_liked_song(user_id, "track_3", "Song 3", "Artist 3", "Album 3", 1999, 210000)
    liked = dbmod.get_liked_songs(user_id)
    song_row_id = liked[0][0]  # liked_songs.id
    g1 = dbmod.get_or_create_genre("Hip-Hop", "genre")
    g2 = dbmod.get_or_create_genre("Hip-Hop", "genre")
    assert g1 == g2  # should dedupe
    g3 = dbmod.get_or_create_genre("Hip-Hop", "vibe")
    assert g3 != g1  # different type
    dbmod.add_song_genre(song_row_id, g1)

    # create_playlist / add_playlist_song / get_playlists / get_playlist_songs
    playlist_id = dbmod.create_playlist(user_id, "spotify_pl_1", "My Mix", "Genre")
    dbmod.add_playlist_song(playlist_id, song_row_id)
    playlists = dbmod.get_playlists(user_id)
    assert len(playlists) == 1
    playlist_songs = dbmod.get_playlist_songs(playlist_id)
    assert len(playlist_songs) == 1
    assert playlist_songs[0][2] == "track_3"  # spotify_track_id

    # create_run / get_latest_run
    run_id_1 = dbmod.create_run(user_id, json.dumps({"Year": ["2000s"]}), 1, 1)
    latest = dbmod.get_latest_run(user_id)
    assert latest is not None
    assert latest[0] == run_id_1

    # SQLite timestamps are only second-resolution by default; ensure created_at differs.
    time.sleep(1.05)
    run_id_2 = dbmod.create_run(user_id, json.dumps({"Artist": ["Artist 3"]}), 1, 1)
    latest2 = dbmod.get_latest_run(user_id)
    assert latest2[0] == run_id_2

