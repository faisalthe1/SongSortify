from flask import Blueprint, request, jsonify
import requests
from database import db
from .genre_map import GENRE_MAP

# used to register all routes at once
spotify_bp = Blueprint('spotify', __name__)


def _extract_token():
    """Read bearer token from Authorization header."""
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return None
    return auth_header.replace('Bearer ', '', 1).strip()


def _year_bucket(year):
    if year is None:
        return 'Unknown'
    decade_start = (int(year) // 10) * 10
    return f'{decade_start}s'

# defined the url so the frontend will get the liked songs
@spotify_bp.route('/spotify/liked-songs')
def get_liked_songs():
    token = _extract_token()
    if not token:
        return jsonify({'error': 'Missing Authorization header'}), 401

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

    # stores all the liked songs
    all_items = []
    url = 'https://api.spotify.com/v1/me/tracks'
    params = {'limit': 50} # returns 50 songs instead of 20 per page

    while url:
        response = requests.get(url, headers=headers, params=params) # gets current page of all 50 songs
        if response.status_code != 200:
            return jsonify(response.json()), response.status_code
        data = response.json()
        all_items.extend(data.get('items', [])) # adds the 50 songs into the list
        url = data.get('next') # returns URL to the next page
        params = {} # clears the params

    # build list of tuples for bulk insert
    songs_to_insert = []
    for item in all_items:
        track = item.get('track')
        if track:
            track_id = track.get('id')
            title = track.get('name', '')
            artist = track.get('artists', [{}])[0].get('name', '') if track.get('artists') else ''
            album_data = track.get('album') or {}
            album_name = album_data.get('name')
            release_date = album_data.get('release_date', '')
            year = int(str(release_date)[:4]) if str(release_date)[:4].isdigit() else None
            duration_ms = track.get('duration_ms')
            if track_id:
                # includes artist id when it sends back liked songs
                artist_id = track.get('artists', [{}])[0].get('id') if track.get('artists') else None
                songs_to_insert.append((track_id, title, artist, album_name, year, duration_ms))

    # delete old songs and insert all new ones in one transaction
    db.delete_user_liked_songs(user_id)
    db.bulk_add_liked_songs(user_id, songs_to_insert)
    return jsonify({'total': len(songs_to_insert)})

# maps the songs to the vibe
# spotify has a feature where it grab numerical values from its api which are attached to songs
def map_vibes(af): # audio features (af) , returns numerical values
    vibes = []
    energy = af.get('energy', 0)
    valence = af.get('valence', 0) # emotional positivity
    danceability = af.get('danceability', 0)
    tempo = af.get('tempo', 0)
    instrumentalness = af.get('instrumentalness', 0)
    acousticness = af.get('acousticness', 0)

    if energy < 0.4:
        vibes.append('Chill')
    if valence > 0.7:
        vibes.append('Upbeat')
    if valence < 0.3:
        vibes.append('Sad')
    if energy > 0.8 and valence >= 0.4 and danceability > 0.6:
        vibes.append('Hype')
    if valence >= 0.4 and valence <= 0.7 and energy < 0.5:
        vibes.append('Romantic')
    if energy > 0.8 and valence < 0.4:
        vibes.append('Aggressive')
    if energy > 0.7 and tempo > 120:
        vibes.append('Workout')
    if instrumentalness > 0.3:
        vibes.append('Focus')
    if danceability > 0.7:
        vibes.append('Party')
    if energy < 0.4 and valence < 0.4 and tempo < 105:
        vibes.append('Late Night')
    if acousticness > 0.6 and energy < 0.5:
        vibes.append('Melodic')

    return vibes

def map_genres(spotify_genres): # list of genre strings the spotify returns, like 'rap', 'hiphop'
    matched = set() # prevents duplicated genres
    for spotify_genre in spotify_genres:
        spotify_genre_lower = spotify_genre.lower()
        for key, value in GENRE_MAP.items():
            if key in spotify_genre_lower:
                matched.add(value)

        # Fallback buckets for broader Spotify genres that are too generic for GENRE_MAP.
        if any(keyword in spotify_genre_lower for keyword in ('indie', 'alternative')):
            matched.add('Indie Rock')
        if any(keyword in spotify_genre_lower for keyword in ('hip hop', 'hip-hop', 'rap', 'trap')):
            matched.add('Hip-Hop')
        if any(keyword in spotify_genre_lower for keyword in ('r&b', 'rnb', 'soul')):
            matched.add('R&B')
        if any(keyword in spotify_genre_lower for keyword in ('k-pop', 'kpop', 'korean pop')):
            matched.add('K-Pop')
        if any(keyword in spotify_genre_lower for keyword in ('reggaeton', 'latin')):
            matched.add('Reggaeton')
        if any(keyword in spotify_genre_lower for keyword in ('afrobeats', 'afrobeat', 'amapiano')):
            matched.add('Afrobeats')
        if any(keyword in spotify_genre_lower for keyword in ('lo-fi', 'lofi', 'jazzhop')):
            matched.add('Lo-Fi')
        if any(keyword in spotify_genre_lower for keyword in ('jazz', 'swing', 'bebop')):
            matched.add('Jazz')
        if any(keyword in spotify_genre_lower for keyword in ('country', 'americana')):
            matched.add('Country')
        if any(keyword in spotify_genre_lower for keyword in ('edm', 'electronic', 'dance', 'house', 'techno', 'trance', 'dubstep')):
            matched.add('EDM')
        if any(keyword in spotify_genre_lower for keyword in ('rock', 'metal', 'punk', 'grunge')):
            matched.add('Rock')
        if 'pop' in spotify_genre_lower and 'k-pop' not in spotify_genre_lower and 'j-pop' not in spotify_genre_lower:
            matched.add('Pop')
    return list(matched)


def _build_year_filters(year_counts, min_count=5):
    decades_count = {}
    exact_years = []

    for item in year_counts:
        year = item.get('year')
        count = item.get('count', 0)
        if year is None:
            continue

        decade = _year_bucket(year)
        decades_count[decade] = decades_count.get(decade, 0) + count
        if count >= min_count:
            exact_years.append(str(year))

    decades = sorted(
        [label for label, count in decades_count.items() if count >= min_count and label != 'Unknown'],
        reverse=True
    )

    return {
        'Decades': decades,
        'Iconic': exact_years
    }


def _tag_user_songs(user_id, headers):
    songs = db.get_liked_songs(user_id)
    if not songs:
        return 0

    track_map = {song[2]: song[0] for song in songs}
    track_ids = list(track_map.keys())

    for i in range(0, len(track_ids), 100):
        batch = track_ids[i:i+100]
        af_response = requests.get(
            'https://api.spotify.com/v1/audio-features',
            headers=headers,
            params={'ids': ','.join(batch)}
        )
        if af_response.status_code != 200:
            continue
        for af in af_response.json().get('audio_features', []):
            if not af:
                continue
            song_id = track_map.get(af['id'])
            if not song_id:
                continue
            for vibe in map_vibes(af):
                genre_id = db.get_or_create_genre(vibe, 'vibe')
                db.add_song_genre(song_id, genre_id)

    artist_id_map = {}
    for i in range(0, len(track_ids), 50):
        batch = track_ids[i:i+50]
        tracks_response = requests.get(
            'https://api.spotify.com/v1/tracks',
            headers=headers,
            params={'ids': ','.join(batch)}
        )
        if tracks_response.status_code != 200:
            continue
        for track in tracks_response.json().get('tracks', []):
            if not track:
                continue
            track_id = track.get('id')
            song_id = track_map.get(track_id)
            artist_id = track.get('artists', [{}])[0].get('id') if track.get('artists') else None
            if artist_id and song_id:
                if artist_id not in artist_id_map:
                    artist_id_map[artist_id] = []
                artist_id_map[artist_id].append(song_id)

    artist_ids = list(artist_id_map.keys())
    for i in range(0, len(artist_ids), 50):
        batch = artist_ids[i:i+50]
        artists_response = requests.get(
            'https://api.spotify.com/v1/artists',
            headers=headers,
            params={'ids': ','.join(batch)}
        )
        if artists_response.status_code != 200:
            continue
        for artist in artists_response.json().get('artists', []):
            if not artist:
                continue
            artist_id = artist.get('id')
            for song_id in artist_id_map.get(artist_id, []):
                for genre in map_genres(artist.get('genres', [])):
                    genre_id = db.get_or_create_genre(genre, 'genre')
                    db.add_song_genre(song_id, genre_id)

    return len(songs)

@spotify_bp.route('/spotify/tag-songs')
def tag_songs():
    # gets the token again from frontend to find the account
    token = _extract_token()
    if not token:
        return jsonify({'error': 'Missing Authorization header'}), 401
    headers = {'Authorization': f'Bearer {token}'}

    # similar to the route before, it gets the user
    me_response = requests.get('https://api.spotify.com/v1/me', headers=headers)
    if me_response.status_code != 200:
        return jsonify(me_response.json()), me_response.status_code
    spotify_id = me_response.json().get('id')
    user = db.get_user_by_spotify_id(spotify_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    user_id = user[0]

    songs = db.get_liked_songs(user_id)
    if not songs:
        return jsonify({'error': 'No liked songs found'}), 404

    tagged_count = _tag_user_songs(user_id, headers)
    return jsonify({'status': 'done', 'tagged': tagged_count})


@spotify_bp.route('/spotify/sort/preview', methods=['POST'])
def sort_preview():
    """
    Preview sorting output using Year and Artist filters.
    Requires songs to be synced first via /spotify/liked-songs.
    """
    token = _extract_token()
    if not token:
        return jsonify({'error': 'Missing Authorization header'}), 401

    payload = request.get_json(silent=True) or {}
    selected_options = payload.get('selected_options', {})
    selected_year_values = selected_options.get('Year', [])
    selected_years = set(selected_year_values)
    selected_artists = set(selected_options.get('Artist', []))

    # alllow both decades and specific years 
    selected_exact_years = set()
    for value in selected_year_values:
        value_text = str(value).strip()
        if value_text.isdigit():
            selected_exact_years.add(int(value_text))

    headers = {'Authorization': f'Bearer {token}'}
    me_response = requests.get('https://api.spotify.com/v1/me', headers=headers)
    if me_response.status_code != 200:
        return jsonify(me_response.json()), me_response.status_code

    spotify_id = me_response.json().get('id')
    user = db.get_user_by_spotify_id(spotify_id)
    if user is None:
        return jsonify({
            'error': 'User not synced yet',
            'hint': 'Call /spotify/liked-songs first to sync songs'
        }), 400

    user_id = user[0]
    songs = db.get_liked_songs(user_id)

    grouped = {}
    matched_count = 0

    for song in songs:
        # columns:
        # id, user_id, spotify_track_id, title, artist, album, year, duration_ms, added_at
        song_id = song[2]
        title = song[3]
        artist = song[4] or 'Unknown Artist'
        # Works for both schemas (year is third-from-last column).
        year = song[-3]
        decade = _year_bucket(year)

        year_match = (
            not selected_year_values
            or decade in selected_years
            or (year is not None and year in selected_exact_years)
        )
        artist_match = not selected_artists or artist in selected_artists
        if not (year_match and artist_match):
            continue

        matched_count += 1
        year_label = str(year) if year is not None and year in selected_exact_years else decade
        bucket_key = f'{year_label} - {artist}'
        grouped.setdefault(bucket_key, []).append({
            'spotify_track_id': song_id,
            'title': title,
            'artist': artist,
            'year': year,
            'decade': decade,
            'year_label': year_label
        })

    return jsonify({
        'status': 'ok',
        'user_id': user_id,
        'total_songs': len(songs),
        'matched_songs': matched_count,
        'group_count': len(grouped),
        'groups': grouped
    })


# endpoint for displaying artists
@spotify_bp.route('/spotify/artists')
def get_artists():
    token = _extract_token()
    if not token:
        return jsonify({'error': 'Missing Authorization header'}), 401

    headers = {'Authorization': f'Bearer {token}'}
    # gets current spotify user
    me_response = requests.get('https://api.spotify.com/v1/me', headers=headers)
    if me_response.status_code != 200:
        return jsonify({'error': 'Spotify auth error', 'status': me_response.status_code}), me_response.status_code

    # gets id
    spotify_id = me_response.json().get('id')
    # looks up the user in db
    user = db.get_user_by_spotify_id(spotify_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    # db user id
    artists = db.get_user_artists(user[0])
    return jsonify({'artists': artists})


@spotify_bp.route('/spotify/filter-options')
def get_filter_options():
    token = _extract_token()
    if not token:
        return jsonify({'error': 'Missing Authorization header'}), 401

    headers = {'Authorization': f'Bearer {token}'}
    me_response = requests.get('https://api.spotify.com/v1/me', headers=headers)
    if me_response.status_code != 200:
        return jsonify({'error': 'Spotify auth error', 'status': me_response.status_code}), me_response.status_code

    spotify_id = me_response.json().get('id')
    user = db.get_user_by_spotify_id(spotify_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    user_id = user[0]
    # If genres are missing (e.g., user synced liked songs but tagging has not run yet),
    # tag on-demand so Genre filters can populate without a manual extra step.
    if not db.get_user_genres(user_id, min_count=1):
        _tag_user_songs(user_id, headers)

    genres = db.get_user_genres(user_id, min_count=5)
    year_counts = db.get_user_year_counts(user_id)
    years = _build_year_filters(year_counts, min_count=5)

    return jsonify({
        'Genre': genres,
        'Year': years
    })

@spotify_bp.route('/spotify/save-playlist', methods=['POST'])
def save_playlist():
    # grabs spotify token
    token = _extract_token()
    if not token:
        return jsonify({'error': 'Missing Authorization header'}), 401

    # reads the body the frontend sends {name: 'playlist name', track_ids: ['id1', 'id2', ...] }
    payload = request.get_json(silent=True) or {}
    # sets default name
    name = payload.get('name', 'My SongSortify Created Mix')
    # list of spotify track ids to add to the playlist
    track_ids = payload.get('track_ids', [])

    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'} # added to headers b/c playlist endpoints require it when sending json

    # gets spotify user id
    me_response = requests.get('https://api.spotify.com/v1/me', headers=headers)
    if me_response.status_code != 200:
        return jsonify({'error': 'Spotify auth error'}), me_response.status_code
    spotify_id = me_response.json().get('id')

    # creates the playlist
    playlist_response = requests.post( # creates a new playlist (request.post)
        f'https://api.spotify.com/v1/users/{spotify_id}/playlists',
        headers=headers,
        json={'name': name, 'public': False, 'description': 'Generated by SongSortify'} # sends playlist details
    )
    if playlist_response.status_code not in (200, 201): # 201 means it was created
        return jsonify({'error': 'Failed to create playlist'}), playlist_response.status_code
    playlist_id = playlist_response.json().get('id') # grabs new playlist id from the response

    # add songs in batches of 100 in playlist
    #convert track ids to spotify URI, spotify:track:abc123
    # uri is for the front end b/c it sends plain track ids

    # spotify uses uri as a way to identify if its a song

    uris = [f'spotify:track:{tid}' for tid in track_ids]
    for i in range(0, len(uris), 100):
        batch = uris[i:i + 100]
        # creates uri
        requests.post(
            f'https://api.spotify.com/v1/playlists/{playlist_id}/tracks',
            headers=headers,
            json={'uris': batch}
        )

    # reutrns playlist url
    playlist_url = f'https://open.spotify.com/playlist/{playlist_id}'
    return jsonify({'playlist': playlist_id, 'playlist_url': playlist_url}), 201

@spotify_bp.route('/spotify/generate', methods=['POST'])
def generate():
    token = _extract_token()
    if not token:
        return jsonify({'error': 'Missing authorization header'}), 401
    
    # reads json, silent=True means if its empty and returns none
    payload = request.get_json(silent=True) or {}
    # which tab the user was on, either vibe, genre, year, artist, etc
    category = payload.get('category', '')
    # list of selected items, like hip-hop, 2010s, 2000s, or drake and eminem
    filters = payload.get('filters', [])

    # gets spotify id
    headers = {'Authorization': f'Bearer {token}'}
    me_response = requests.get('https://api.spotify.com/v1/me', headers=headers)
    if me_response.status_code != 200:
        return jsonify({'error': 'Spotify auth error'}), me_response.status_code
    spotify_id = me_response.json().get('id')

    # looks at spotify id and if its not found, that means liked songs for a user isnt synced
    user = db.get_user_by_spotify_id(spotify_id)
    if not user:
        return jsonify({'error': 'User isnt synced'}), 400
    user_id = user[0]

    # holds songs that is being returned by filters
    matched_rows = []

    # artists
    if category == 'Artist':
        # converts filters list to a set
        filter_set = set(filters)
        # loads db songs liked songs
        songs = db.get_liked_songs(user_id)
        # keeps only songs where artist name is selected
        matched_rows = [s for s in songs if s[4] in filter_set]

    # year (same as artist)
    elif category == 'Year':
        filter_set = set(filters)
        songs = db.get_liked_songs(user_id)
        for song in songs:
            year = song[8]
            # converts year to a decade
            decade = _year_bucket(year)
            # matches if user picks a specific year
            if decade in filter_set or (year is not None and str(year) in filter_set):
                matched_rows.append(song)

    # genre and vibe
    # genre and vibe handle the same
    elif category in ('Genre', 'Vibe'):
        # converts to llower
        genre_type = category.lower()
        matched_rows = db.get_songs_by_genre_filters(user_id, filters, genre_type)

    # loops through each song within matched_rows and then converts it into the tracks dictionary
    tracks = [
        {
            'spotify_track_id': song[2],
            'title': song[3],
            'artist': song[4],
            'image': song[6],
        }
        for song in matched_rows
    ]

    return jsonify({'tracks': tracks, 'total': len(tracks)})