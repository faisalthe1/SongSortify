import sqlite3
import os

# DB in project root so it works whether we run from backend/ or project root
DB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_FILE = os.path.join(DB_DIR, 'song_sortify.db')
SCHEMA = os.path.join(os.path.dirname(__file__), 'schema.sql')


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    # SQLite does not enforce foreign keys unless enabled per connection.
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db():
    """Run this once to create tables."""
    with get_connection() as conn:
        with open(SCHEMA, 'r', encoding='utf-8') as schema_file:
            conn.executescript(schema_file.read())


# Users

def create_user(spotify_id, display_name, email):
    with get_connection() as conn:
        conn.execute(
            'INSERT INTO users (spotify_id, display_name, email) VALUES (?, ?, ?)',
            (spotify_id, display_name, email)
        )
        user_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
    return user_id


def get_user_by_id(user_id):
    with get_connection() as conn:
        row = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    return row  # returns tuple like (1, 'spotify_123', 'Suraj', 's@email.com', '2025-02-21')


def get_user_by_spotify_id(spotify_id):
    with get_connection() as conn:
        row = conn.execute('SELECT * FROM users WHERE spotify_id = ?', (spotify_id,)).fetchone()
    return row


# Spotify Tokens

def save_tokens(user_id, access_token, refresh_token, expires_at):
    with get_connection() as conn:
        conn.execute('DELETE FROM spotify_tokens WHERE user_id = ?', (user_id,))
        conn.execute(
            'INSERT INTO spotify_tokens (user_id, access_token, refresh_token, expires_at) VALUES (?, ?, ?, ?)',
            (user_id, access_token, refresh_token, expires_at)
        )


def get_tokens(user_id):
    with get_connection() as conn:
        row = conn.execute(
            'SELECT * FROM spotify_tokens WHERE user_id = ? ORDER BY created_at DESC LIMIT 1',
            (user_id,)
        ).fetchone()
    return row


# Liked Songs

def add_liked_song(user_id, spotify_track_id, title, artist):
    with get_connection() as conn:
        conn.execute(
            'INSERT INTO liked_songs (user_id, spotify_track_id, title, artist) VALUES (?, ?, ?, ?)',
            (user_id, spotify_track_id, title, artist)
        )


def get_liked_songs(user_id):
    with get_connection() as conn:
        rows = conn.execute('SELECT * FROM liked_songs WHERE user_id = ?', (user_id,)).fetchall()
    return rows


def delete_user_liked_songs(user_id):
    """Clear liked songs for a user (used before re-sync from Spotify)."""
    with get_connection() as conn:
        conn.execute('DELETE FROM liked_songs WHERE user_id = ?', (user_id,))