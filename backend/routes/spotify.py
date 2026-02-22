from flask import Blueprint, request, jsonify
import requests

# used to register all routes at once
spotify_bp = Blueprint('spotify', __name__)

# defined the url so the frontned will to get the liked songs
@spotify_bp.route('/spotify/liked-songs')
# gets called when the url is shown
def get_liked_songs():
    # gets token from frontend (knows whch spotify user to fetch songs)
    token = request.headers.get('Authorization')
    # frontend sends the token as bearer, this stops it
    token = token.replace('Bearer ', '')

    # makes a get request to the spotfy api
    response = requests.get(
        'https://api.spotify.com/v1/me/tracks',
        # sends the token back to spotify so it knows who is asking
        headers={'Authorization': f'Bearer {token}'}
    )
    # sends spotifys response back to the frontend as a json file
    return jsonify(response.json())