from flask import Flask
from dotenv import load_dotenv
from routes.spotify import spotify_bp
from routes.lastfm import lastfm_bp

load_dotenv()

app = Flask(__name__)

# creates instance of the blueprint method from spotif.py and lastfm.py
app.register_blueprint(spotify_bp)
app.register_blueprint(lastfm_bp)

@app.route('/')
def index():
    return {"status": "ok"}

if __name__ == '__main__':
    app.run(debug=True)