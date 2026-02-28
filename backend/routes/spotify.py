from flask import Blueprint, request, jsonify
import requests
from database import db

# used to register all routes at once
spotify_bp = Blueprint('spotify', __name__)

# defined the url so the frontend will get the liked songs
@spotify_bp.route('/spotify/liked-songs')
def get_liked_songs():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'error': 'Missing Authorization header'}), 401
    token = token.replace('Bearer ', '')

    headers = {'Authorization': f'Bearer {token}'}

    # Get current user from Spotify
    me_response = requests.get('https://api.spotify.com/v1/me', headers=headers)
    if me_response.status_code != 200:
        return jsonify(me_response.json()), me_response.status_code

    me_data = me_response.json()
    spotify_id = me_data.get('id')
    display_name = me_data.get('display_name', '')
    email = me_data.get('email', '')

    # Create or get user in database
    user = db.get_user_by_spotify_id(spotify_id)
    if user is None:
        user_id = db.create_user(spotify_id, display_name, email or f'{spotify_id}@spotify.user')
    else:
        user_id = user[0]

    # Fetch liked songs from Spotify
    response = requests.get(
        'https://api.spotify.com/v1/me/tracks',
        headers=headers
    )
    if response.status_code != 200:
        return jsonify(response.json()), response.status_code

    data = response.json()

    # Save liked songs to database (clear old, add fresh)
    db.delete_user_liked_songs(user_id)
    for item in data.get('items', []):
        track = item.get('track')
        if track:
            track_id = track.get('id')
            title = track.get('name', '')
            artist = track.get('artists', [{}])[0].get('name', '') if track.get('artists') else ''
            if track_id:
                db.add_liked_song(user_id, track_id, title, artist)

    return jsonify(data)