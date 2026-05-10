"""
Spotify Daily Song Logger - Backend
Fetches recent tracks, enriches with genre/social data,
logs to CSV, and stores in SQLite database.
"""

import os
import csv
import json
import sqlite3
import re
from datetime import datetime, date
from typing import Optional
import requests
from dotenv import load_dotenv


# ─── CONFIG ──────────────────────────────────────────────────────────────────

load_dotenv() 
SPOTIFY_CLIENT_ID     = os.getenv("SPOTIFY_CLIENT_ID", "not found")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET", "not found")
SPOTIFY_REFRESH_TOKEN = os.getenv("SPOTIFY_REFRESH_TOKEN", "not found")

DB_PATH  = "spotify_logs.db"
CSV_DIR  = "csv_exports"
SONGS_PER_DAY = 5


# ─── AUTH ─────────────────────────────────────────────────────────────────────

def get_access_token() -> str:
    """Exchange refresh token for a fresh access token."""

    resp = requests.post(
        "https://accounts.spotify.com/api/token",
        data={
            "grant_type":    "refresh_token",
            "refresh_token": SPOTIFY_REFRESH_TOKEN,
        },
        auth=(SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET),
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def get_auth_url() -> str:
    """Generate Spotify OAuth authorization URL."""
    scopes = "user-read-recently-played user-top-read"
    return (
        f"https://accounts.spotify.com/authorize"
        f"?client_id={SPOTIFY_CLIENT_ID}"
        f"&response_type=code"
        f"&redirect_uri=http://devmizu.tech/callback"
        f"&scope={scopes.replace(' ', '%20')}"
    )


def exchange_code_for_tokens(code: str) -> dict:
    """Exchange authorization code for access + refresh tokens."""
    resp = requests.post(
        "https://accounts.spotify.com/api/token",
        data={
            "grant_type":   "authorization_code",
            "code":         code,
            "redirect_uri": "http://devmizu.tech/callback",
        },
        auth=(SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET),
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


# ─── SPOTIFY DATA ─────────────────────────────────────────────────────────────
def get_seed_tracks() -> list[str]:
    return [""]

def get_seed_artists() -> list[str]:
    """Set specific artists"""
    return [""]

def get_seed_genres() -> list[str]:
    """Set specific genres"""
    return ["jpop", "jrock", "jindie"]


def fetch_recommendations(token: str, limit: int = 10) -> list[dict]:
    """Fetch recommendations of specified genres, artists, or tracks from Spotify."""
    resp = requests.get(
        "https://api.spotify.com/v1/recommendations",
        headers={"Authorization": f"Bearer {token}"},
        params={"limit": limit,"seed_artists": ",".join(get_seed_artists()), "seed_genres": ",".join(get_seed_genres()), "seed_tracks": ",".join(get_seed_tracks()) },
        timeout=10,
    )

    resp.raise_for_status()
    items = resp.json().get("items", [])
    return format_tracks(items)

def fetch_track_analysis(token: str, track: str = "") -> list[dict]:
    resp = requests.get(
        "https://api.spotify.com/v1/",
        headers={"Authorization": f"Bearer {token}"},
        params={"limit": limit,"seed_artists": ",".join(get_seed_artists()), "seed_genres": ",".join(get_seed_genres()), "seed_tracks": ",".join(get_seed_tracks()) },
        timeout=10,
    )

    resp.raise_for_status()
    items = resp.json().get("items", [])
    return format_tracks(items)


def fetch_recently_played(token: str, limit: int = 20) -> list[dict]:
    """Fetch recently played tracks from Spotify."""
    resp = requests.get(
        "https://api.spotify.com/v1/me/player/recently-played",
        headers={"Authorization": f"Bearer {token}"},
        params={"limit": limit},
        timeout=10,
    )
    resp.raise_for_status()
    items = resp.json().get("items", [])

    return format_tracks(items)

def fetch_artist_details(token: str, artist_id: str) -> dict:
    """Fetch artist genres and follower count."""
    resp = requests.get(
        f"https://api.spotify.com/v1/artists/{artist_id}",
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    return {
        "genres":      data.get("genres", []),
        "followers":   data.get("followers", {}).get("total", 0),
        "popularity":  data.get("popularity", 0),
        "artist_url":  data.get("external_urls", {}).get("spotify", ""),
        "artist_image":(data["images"][0]["url"] if data.get("images") else ""),
    }


def extract_social_links(bio_text: str) -> dict:
    """Parse social media links from an artist bio string."""
    patterns = {
        "instagram": r"(?:https?://)?(?:www\.)?instagram\.com/[\w.]+",
        "twitter":   r"(?:https?://)?(?:www\.)?(?:twitter|x)\.com/[\w]+",
        "facebook":  r"(?:https?://)?(?:www\.)?facebook\.com/[\w.]+",
        "youtube":   r"(?:https?://)?(?:www\.)?youtube\.com/[\w@/]+",
        "tiktok":    r"(?:https?://)?(?:www\.)?tiktok\.com/@[\w.]+",
        "website":   r"https?://(?!(?:www\.)?(?:spotify|instagram|twitter|x|facebook|youtube|tiktok)\.com)[\w./\-?=&%]+",
    }
    links = {}
    for platform, pattern in patterns.items():
        match = re.search(pattern, bio_text, re.IGNORECASE)
        if match:
            url = match.group(0)
            if not url.startswith("http"):
                url = "https://" + url
            links[platform] = url
    return links


def enrich_tracks(token: str, tracks: list[dict]) -> list[dict]:
    """Add genre and social link data to each track."""
    enriched = []
    for track in tracks:
        artist = fetch_artist_details(token, track["artist_id"])
        track["genres"]       = ", ".join(artist["genres"][:3]) if artist["genres"] else "Unknown"
        track["followers"]    = artist["followers"]
        track["popularity"]   = artist["popularity"]
        track["artist_url"]   = artist["artist_url"]
        track["artist_image"] = artist["artist_image"]
        # Social links: Spotify doesn't expose bios via public API,
        # so we store the Spotify artist URL; users can extend with
        # a MusicBrainz/LastFM lookup for deeper bio parsing.
        track["social_links"] = json.dumps({
            "spotify": artist["artist_url"],
        })
        enriched.append(track)
    return enriched

def format_tracks(items: list[dict]) -> list[dict]:
    """Format retrieved tracks for display"""
    tracks = []
    seen = set()
    for item in items:
        track = item["track"]
        tid = track["id"]
        if tid in seen:
            continue
        seen.add(tid)
        tracks.append({
            "id":          tid,
            "name":        track["name"],
            "artist_id":   track["artists"][0]["id"],
            "artist_name": track["artists"][0]["name"],
            "album_name":  track["album"]["name"],
            "album_image": (track["album"]["images"][0]["url"]
                           if track["album"]["images"] else ""),
            "played_at":   item["played_at"],
            "preview_url": track.get("preview_url", ""),
            "track_url":   track["external_urls"].get("spotify", ""),
        })

    return tracks[:SONGS_PER_DAY]


# ─── VIDEO CONTENT ────────────────────────────────────────────────────────────

def generate_video_metadata(tracks: list[dict], log_date: str) -> dict:
    """Generate YouTube/TikTok-ready video title, description, and tags."""
    song_lines = "\n".join(
        f"{i+1}. {t['name']} — {t['artist_name']} ({t['genres'].split(',')[0].strip().title() if t['genres'] != 'Unknown' else 'Music'})"
        for i, t in enumerate(tracks)
    )
    artist_names = ", ".join(t["artist_name"] for t in tracks)
    all_genres   = list({
        g.strip().title()
        for t in tracks
        for g in t["genres"].split(",")
        if g.strip() and g.strip() != "Unknown"
    })
    hashtag_artists = " ".join(
        "#" + t["artist_name"].replace(" ", "") for t in tracks
    )

    title = f"🎵 My Top 5 Songs Today ({log_date}) | Daily Music Log"

    description = f"""Here are the 5 songs I've been listening to today!

{song_lines}

📅 Date: {log_date}
🎧 Genres: {', '.join(all_genres[:5]) if all_genres else 'Mixed'}

Follow along as I share my daily listening trends and discover new music together!

Artists featured: {artist_names}

---
🔔 Subscribe for daily music logs!
📱 Follow me on socials for more music content

#DailyMusic #MusicLog #NowPlaying #SpotifyWrapped {hashtag_artists}
"""

    tags = (
        ["daily music", "music log", "now playing", "spotify", "music recommendation",
         "song of the day", "music discovery"]
        + [g.lower() for g in all_genres[:5]]
        + [t["artist_name"].lower() for t in tracks]
        + [t["name"].lower() for t in tracks]
    )

    return {
        "title":       title,
        "description": description,
        "tags":        tags,
        "date":        log_date,
    }


# ─── CSV EXPORT ───────────────────────────────────────────────────────────────

FIELDNAMES = [
    "date", "song_name", "artist_name", "album_name",
    "genre", "social_links", "artist_url", "track_url",
    "popularity", "followers", "played_at",
]


def export_to_csv(tracks: list[dict], log_date: str) -> str:
    """Write today's tracks to a dated CSV file. Returns filepath."""
    os.makedirs(CSV_DIR, exist_ok=True)
    filepath = os.path.join(CSV_DIR, f"songs_{log_date}.csv")

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for t in tracks:
            writer.writerow({
                "date":        log_date,
                "song_name":   t["name"],
                "artist_name": t["artist_name"],
                "album_name":  t["album_name"],
                "genre":       t["genres"],
                "social_links":t["social_links"],
                "artist_url":  t["artist_url"],
                "track_url":   t["track_url"],
                "popularity":  t["popularity"],
                "followers":   t["followers"],
                "played_at":   t["played_at"],
            })
    print(f"✅ CSV saved → {filepath}")
    return filepath


# ─── DATABASE ─────────────────────────────────────────────────────────────────

def init_db(db_path: str = DB_PATH):
    """Create tables if they don't exist."""
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS songs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT NOT NULL,
            song_name   TEXT NOT NULL,
            artist_name TEXT NOT NULL,
            album_name  TEXT NOT NULL,
            genre       TEXT,
            social_links TEXT,
            artist_url  TEXT,
            track_url   TEXT,
            popularity  INTEGER,
            followers   INTEGER,
            played_at   TEXT,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS video_metadata (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT NOT NULL UNIQUE,
            title       TEXT NOT NULL,
            description TEXT NOT NULL,
            tags        TEXT NOT NULL,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def insert_songs(tracks: list[dict], log_date: str, db_path: str = DB_PATH):
    """Insert track rows into the database."""
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    for t in tracks:
        c.execute("""
            INSERT INTO songs
            (date, song_name, artist_name, album_name, genre,
             social_links, artist_url, track_url, popularity, followers, played_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (
            log_date, t["name"], t["artist_name"], t["album_name"],
            t["genres"], t["social_links"], t["artist_url"],
            t["track_url"], t["popularity"], t["followers"], t["played_at"],
        ))
    conn.commit()
    conn.close()
    print(f"✅ {len(tracks)} songs inserted into DB")


def insert_video_metadata(meta: dict, db_path: str = DB_PATH):
    """Upsert video metadata for the day."""
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("""
        INSERT INTO video_metadata (date, title, description, tags)
        VALUES (?,?,?,?)
        ON CONFLICT(date) DO UPDATE SET
            title=excluded.title,
            description=excluded.description,
            tags=excluded.tags
    """, (
        meta["date"], meta["title"], meta["description"],
        json.dumps(meta["tags"]),
    ))
    conn.commit()
    conn.close()
    print(f"✅ Video metadata saved for {meta['date']}")


def get_all_logs(db_path: str = DB_PATH) -> dict:
    """Return all songs and video metadata from the DB as dicts."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    songs = [dict(r) for r in c.execute("SELECT * FROM songs ORDER BY date DESC, id DESC")]
    videos = [dict(r) for r in c.execute("SELECT * FROM video_metadata ORDER BY date DESC")]
    conn.close()
    return {"songs": songs, "videos": videos}


# ─── MAIN ─────────────────────────────────────────────────────────────────────

def run_daily_log():
    """Full pipeline: fetch → enrich → CSV → DB → video metadata."""
    log_date = date.today().isoformat()
    print(f"\n🎵 Spotify Daily Logger — {log_date}\n")

    token = get_access_token()
    print("🔑 Access token acquired")

    tracks = fetch_recommendations(token)
    print(f"🎧 Fetched {len(tracks)} recommended tracks")

    tracks = enrich_tracks(token, tracks)
    print("✨ Tracks enriched with genre + social data")

    csv_path = export_to_csv(tracks, log_date)

    init_db()
    insert_songs(tracks, log_date)

    video_meta = generate_video_metadata(tracks, log_date)
    insert_video_metadata(video_meta)

    print(f"\n📋 Video Title:\n{video_meta['title']}")
    print(f"\n📝 Description preview:\n{video_meta['description'][:200]}...")
    print(f"\n🏷️  Tags: {', '.join(video_meta['tags'][:8])}...")
    print("\n✅ Done!\n")

    return {"tracks": tracks, "video_meta": video_meta, "csv_path": csv_path}


if __name__ == "__main__":
    run_daily_log()
