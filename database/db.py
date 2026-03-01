import sqlite3
import os

# DB in project root so it works whether we run from backend/ or project root
DB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_FILE = os.path.join(DB_DIR, 'song_sortify.db')
SCHEMA = os.path.join(os.path.dirname(__file__), 'schema.sql')


def get_connection():
    return sqlite3.connect(DB_FILE)


def init_db():
    """Run this once to create tables."""
    conn = get_connection()
    conn.executescript(open(SCHEMA).read())
    conn.close()


# Users

def create_user(spotify_id, display_name, email):
    conn = get_connection()
    conn.execute(
        'INSERT INTO users (spotify_id, display_name, email) VALUES (?, ?, ?)',
        (spotify_id, display_name, email)
    )
    conn.commit()
    user_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
    conn.close()
    return user_id


def get_user_by_id(user_id):
    conn = get_connection()
    row = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    return row  # returns tuple like (1, 'spotify_123', 'Suraj', 's@email.com', '2025-02-21')


def get_user_by_spotify_id(spotify_id):
    conn = get_connection()
    row = conn.execute('SELECT * FROM users WHERE spotify_id = ?', (spotify_id,)).fetchone()
    conn.close()
    return row


# Spotify Tokens

def save_tokens(user_id, access_token, refresh_token, expires_at):
    conn = get_connection()
    conn.execute('DELETE FROM spotify_tokens WHERE user_id = ?', (user_id,))
    conn.execute(
        'INSERT INTO spotify_tokens (user_id, access_token, refresh_token, expires_at) VALUES (?, ?, ?, ?)',
        (user_id, access_token, refresh_token, expires_at)
    )
    conn.commit()
    conn.close()


def get_tokens(user_id):
    conn = get_connection()
    row = conn.execute(
        'SELECT * FROM spotify_tokens WHERE user_id = ? ORDER BY created_at DESC LIMIT 1',
        (user_id,)
    ).fetchone()
    conn.close()
    return row


# Liked Songs

def add_liked_song(user_id, spotify_track_id, title, artist):
    conn = get_connection()
    conn.execute(
        'INSERT INTO liked_songs (user_id, spotify_track_id, title, artist) VALUES (?, ?, ?, ?)',
        (user_id, spotify_track_id, title, artist)
    )
    conn.commit()
    conn.close()


def get_liked_songs(user_id):
    conn = get_connection()
    rows = conn.execute('SELECT * FROM liked_songs WHERE user_id = ?', (user_id,)).fetchall()
    conn.close()
    return rows


def delete_user_liked_songs(user_id):
    """Clear liked songs for a user (used before re-sync from Spotify)."""
    conn = get_connection()
    conn.execute('DELETE FROM liked_songs WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()