# app.py - Flask Backend for Tamil Music Player with Recommendations
import os
import random
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Tamil songs database with metadata
TAMIL_SONGS = [
    {"id": 1, "title": "Nenjukkul Peidhidum", "artist": "Harris Jayaraj, Karthik", "album": "Vaaranam Aayiram", "year": 2008, "genre": "Romantic", "popularity": 95, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"},
    {"id": 2, "title": "Oru Naalil", "artist": "Yuvan Shankar Raja, Vijay Yesudas", "album": "Pudhupettai", "year": 2006, "genre": "Melody", "popularity": 88, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3"},
    {"id": 3, "title": "Aval Ukandha", "artist": "A.R. Rahman, Shreya Ghoshal", "album": "Sillunu Oru Kaadhal", "year": 2006, "genre": "Romantic", "popularity": 92, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3"},
    {"id": 4, "title": "Munbe Vaa", "artist": "A.R. Rahman, Shreya Ghoshal", "album": "Sillunu Oru Kaadhal", "year": 2006, "genre": "Love", "popularity": 98, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3"},
    {"id": 5, "title": "Yaaro Ivan", "artist": "G.V. Prakash, Gana Bala", "album": "Udhayam NH4", "year": 2013, "genre": "Mass", "popularity": 85, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3"},
    {"id": 6, "title": "Thalli Pogathey", "artist": "A.R. Rahman, Sid Sriram", "album": "Achcham Yenbadhu Madamaiyada", "year": 2016, "genre": "Romantic", "popularity": 94, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3"},
    {"id": 7, "title": "Why This Kolaveri Di", "artist": "Anirudh Ravichander, Dhanush", "album": "3", "year": 2011, "genre": "Folk", "popularity": 99, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-7.mp3"},
    {"id": 8, "title": "Aathi", "artist": "A.R. Rahman, Sukhwinder Singh", "album": "Kadal", "year": 2012, "genre": "Mass", "popularity": 82, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3"},
    {"id": 9, "title": "Kanave Kanave", "artist": "Anirudh, David", "album": "David", "year": 2013, "genre": "Romantic", "popularity": 91, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-9.mp3"},
    {"id": 10, "title": "Yennai Arindhaal", "artist": "Harris Jayaraj", "album": "Yennai Arindhaal", "year": 2015, "genre": "Inspirational", "popularity": 87, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"},
    {"id": 11, "title": "Mersal Arasan", "artist": "A.R. Rahman", "album": "Mersal", "year": 2017, "genre": "Mass", "popularity": 90, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3"},
    {"id": 12, "title": "Rowdy Baby", "artist": "Dhee, Yuvan Shankar Raja", "album": "Maari 2", "year": 2018, "genre": "Party", "popularity": 96, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3"},
    {"id": 13, "title": "Maruvaarthai", "artist": "Sid Sriram", "album": "Enai Noki Paayum Thota", "year": 2019, "genre": "Romantic", "popularity": 93, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3"},
    {"id": 14, "title": "Vaathi Coming", "artist": "Anirudh, Gana Balachandar", "album": "Master", "year": 2020, "genre": "Party", "popularity": 97, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3"},
    {"id": 15, "title": "Arabic Kuthu", "artist": "Anirudh, Jonita Gandhi", "album": "Beast", "year": 2022, "genre": "Party", "popularity": 98, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3"},
    {"id": 16, "title": "Naa Ready", "artist": "Anirudh, Asal Kolaar", "album": "Leo", "year": 2023, "genre": "Mass", "popularity": 95, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-7.mp3"},
    {"id": 17, "title": "Ordinary Person", "artist": "Anirudh, Nikhita Gandhi", "album": "Leo", "year": 2023, "genre": "Melody", "popularity": 89, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3"},
    {"id": 18, "title": "Jimikki Ponnu", "artist": "Anirudh, Jonita Gandhi", "album": "Varisu", "year": 2023, "genre": "Party", "popularity": 92, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-9.mp3"},
    {"id": 19, "title": "Chillax", "artist": "Yuvan Shankar Raja, Asal Kolaar", "album": "Joe", "year": 2023, "genre": "Fun", "popularity": 86, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"},
    {"id": 20, "title": "Kaavaalaa", "artist": "Anirudh, Shilpa Rao", "album": "Jailer", "year": 2023, "genre": "Party", "popularity": 96, "src": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3"},
]

# User listening history (for recommendations)
user_history = []

def get_recommendations(limit=10):
    """Generate personalized recommendations based on user listening history"""
    if not user_history:
        # Return random popular songs if no history
        return random.sample([s for s in TAMIL_SONGS if s["popularity"] >= 85], min(limit, len(TAMIL_SONGS)))
    
    # Analyze user's favorite genres and artists
    genre_count = {}
    artist_count = {}
    for song_id in user_history:
        song = next((s for s in TAMIL_SONGS if s["id"] == song_id), None)
        if song:
            genre_count[song["genre"]] = genre_count.get(song["genre"], 0) + 1
            artist_count[song["artist"]] = artist_count.get(song["artist"], 0) + 1
    
    # Score songs based on user preferences
    scored_songs = []
    for song in TAMIL_SONGS:
        if song["id"] in user_history:
            continue  # Don't recommend already listened songs
        
        score = 0
        # Genre matching
        score += genre_count.get(song["genre"], 0) * 3
        # Artist matching
        score += artist_count.get(song["artist"], 0) * 5
        # Popularity bonus
        score += song["popularity"] / 20
        
        scored_songs.append((score, song))
    
    scored_songs.sort(reverse=True, key=lambda x: x[0])
    recommendations = [song for score, song in scored_songs[:limit]]
    
    # If not enough recommendations, add popular songs
    if len(recommendations) < limit:
        remaining = limit - len(recommendations)
        popular_songs = [s for s in TAMIL_SONGS if s not in recommendations and s["id"] not in user_history]
        recommendations.extend(random.sample(popular_songs, min(remaining, len(popular_songs))))
    
    return recommendations

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/songs')
def get_songs():
    """Get all songs"""
    return jsonify(TAMIL_SONGS)

@app.route('/api/search')
def search_songs():
    """Search songs by title, artist, or album"""
    query = request.args.get('q', '').lower().strip()
    if not query:
        return jsonify([])
    
    results = []
    for song in TAMIL_SONGS:
        if (query in song['title'].lower() or 
            query in song['artist'].lower() or 
            query in song['album'].lower()):
            results.append(song)
    
    return jsonify(results)

@app.route('/api/recommend')
def recommend_songs():
    """Get personalized recommendations"""
    recommendations = get_recommendations(limit=10)
    return jsonify(recommendations)

@app.route('/api/trending')
def trending_songs():
    """Get trending/popular songs"""
    trending = sorted(TAMIL_SONGS, key=lambda x: x['popularity'], reverse=True)[:12]
    return jsonify(trending)

@app.route('/api/genre/<genre>')
def genre_songs(genre):
    """Get songs by genre"""
    filtered = [s for s in TAMIL_SONGS if s['genre'].lower() == genre.lower()]
    return jsonify(filtered)

@app.route('/api/artists')
def get_artists():
    """Get unique artists list"""
    artists = list(set([s['artist'] for s in TAMIL_SONGS]))
    return jsonify(sorted(artists))

@app.route('/api/genres')
def get_genres():
    """Get unique genres list"""
    genres = list(set([s['genre'] for s in TAMIL_SONGS]))
    return jsonify(sorted(genres))

@app.route('/api/listen/<int:song_id>', methods=['POST'])
def record_listen(song_id):
    """Record that a user listened to a song (for recommendations)"""
    if song_id not in user_history:
        user_history.insert(0, song_id)
        # Keep only last 50 songs in history
        while len(user_history) > 50:
            user_history.pop()
    return jsonify({"status": "recorded", "history_length": len(user_history)})

@app.route('/api/random')
def random_songs():
    """Get random songs"""
    count = min(int(request.args.get('count', 6)), len(TAMIL_SONGS))
    random_songs_list = random.sample(TAMIL_SONGS, count)
    return jsonify(random_songs_list)

if __name__ == '__main__':
    app.run(debug=True, port=5000)