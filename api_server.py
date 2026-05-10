"""
Spotify Daily Logger — Local API Server
Exposes the spotify_fetcher pipeline over HTTP so the React
frontend can trigger syncs and read results.

Run:  python api_server.py
Then: open the React app (served separately, e.g. via Vite on :5173)

Endpoints
─────────
POST /api/sync                  Run the full daily pipeline
GET  /api/logs                  All songs + video metadata from DB
GET  /api/logs/today            Today's songs + video metadata
GET  /api/status                Server + credential health check
POST /api/credentials           Save credentials to .env at runtime
GET  /api/export/csv            Download today's CSV
"""

import json
import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv, set_key
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

import spotify_fetcher as sf

# ── Bootstrap ────────────────────────────────────────────────────────────────

ENV_PATH = Path(".env")
load_dotenv(ENV_PATH)

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173", "http://localhost:3000"])


# ── Helpers ──────────────────────────────────────────────────────────────────

def _creds_present() -> bool:
    return all([
        os.getenv("SPOTIFY_CLIENT_ID"),
        os.getenv("SPOTIFY_CLIENT_SECRET"),
        os.getenv("SPOTIFY_REFRESH_TOKEN"),
    ])


def _reload_fetcher_env():
    """Refresh the module-level credential vars after a runtime .env update."""
    sf.SPOTIFY_CLIENT_ID     = os.getenv("SPOTIFY_CLIENT_ID", "")
    sf.SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET", "")
    sf.SPOTIFY_REFRESH_TOKEN = os.getenv("SPOTIFY_REFRESH_TOKEN", "")


def _error(msg: str, code: int = 400):
    return jsonify({"ok": False, "error": msg}), code


# ── Routes ───────────────────────────────────────────────────────────────────

@app.get("/api/status")
def status():
    return jsonify({
        "ok":             True,
        "creds_present":  _creds_present(),
        "db_exists":      Path(sf.DB_PATH).exists(),
        "today":          date.today().isoformat(),
    })


@app.post("/api/credentials")
def save_credentials():
    """
    Accepts { clientId, clientSecret, refreshToken } and writes them to
    the .env file so they survive server restarts.
    """
    body = request.get_json(silent=True) or {}
    mapping = {
        "clientId":     "SPOTIFY_CLIENT_ID",
        "clientSecret": "SPOTIFY_CLIENT_SECRET",
        "refreshToken": "SPOTIFY_REFRESH_TOKEN",
    }
    missing = [k for k in mapping if not body.get(k)]
    if missing:
        return _error(f"Missing fields: {', '.join(missing)}")

    ENV_PATH.touch(exist_ok=True)
    for js_key, env_key in mapping.items():
        set_key(str(ENV_PATH), env_key, body[js_key])
        os.environ[env_key] = body[js_key]

    _reload_fetcher_env()
    return jsonify({"ok": True, "message": "Credentials saved."})


@app.post("/api/sync")
def sync():
    """
    Run the full daily pipeline:
      1. Refresh Spotify access token
      2. Fetch 5 recent unique tracks
      3. Enrich with artist genres + social links
      4. Export to CSV
      5. Upsert into SQLite
      6. Generate + save video metadata
    Returns the enriched tracks and video metadata as JSON.
    """
    if not _creds_present():
        return _error("Spotify credentials are not configured. POST /api/credentials first.", 401)

    log_date = date.today().isoformat()
    steps = []

    try:
        steps.append("Acquiring access token...")
        token = sf.get_access_token()

        steps.append("Fetching recently played tracks...")
        tracks = sf.fetch_recently_played(token)
        if not tracks:
            return _error("No recently played tracks found on this Spotify account.")

        steps.append(f"Fetched {len(tracks)} tracks. Enriching with genre + social data...")
        tracks = sf.enrich_tracks(token, tracks)

        steps.append("Exporting to CSV...")
        csv_path = sf.export_to_csv(tracks, log_date)

        steps.append("Saving to database...")
        sf.init_db()
        sf.insert_songs(tracks, log_date)

        steps.append("Generating video metadata...")
        video_meta = sf.generate_video_metadata(tracks, log_date)
        sf.insert_video_metadata(video_meta)

        steps.append(f"Done — logged {len(tracks)} songs for {log_date}.")

        # Normalise keys for the frontend (fetcher uses "name", "genres" etc.)
        serialised_tracks = [
            {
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
                "album_image": t.get("album_image", ""),
            }
            for t in tracks
        ]

        return jsonify({
            "ok":        True,
            "date":      log_date,
            "tracks":    serialised_tracks,
            "video":     video_meta,
            "csv_path":  csv_path,
            "steps":     steps,
        })

    except Exception as exc:  # noqa: BLE001
        return _error(f"[{steps[-1] if steps else 'startup'}] {exc}", 500)


@app.get("/api/logs")
def logs():
    """Return every song row and video metadata row from the DB."""
    if not Path(sf.DB_PATH).exists():
        return jsonify({"ok": True, "songs": [], "videos": []})
    try:
        data = sf.get_all_logs()
        return jsonify({"ok": True, **data})
    except Exception as exc:  # noqa: BLE001
        return _error(str(exc), 500)


@app.get("/api/logs/today")
def logs_today():
    """Return only today's songs and video metadata."""
    today = date.today().isoformat()
    if not Path(sf.DB_PATH).exists():
        return jsonify({"ok": True, "songs": [], "video": None, "date": today})
    try:
        import sqlite3
        conn = sqlite3.connect(sf.DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        songs = [dict(r) for r in
                 c.execute("SELECT * FROM songs WHERE date=? ORDER BY id", (today,))]
        row = c.execute(
            "SELECT * FROM video_metadata WHERE date=?", (today,)
        ).fetchone()
        video = dict(row) if row else None
        if video:
            video["tags"] = json.loads(video["tags"])
        conn.close()
        return jsonify({"ok": True, "songs": songs, "video": video, "date": today})
    except Exception as exc:  # noqa: BLE001
        return _error(str(exc), 500)


@app.get("/api/export/csv")
def export_csv():
    """Download today's CSV file if it exists."""
    today = date.today().isoformat()
    path = Path(sf.CSV_DIR) / f"songs_{today}.csv"
    if not path.exists():
        return _error(f"No CSV found for {today}. Run /api/sync first.", 404)
    return send_file(str(path.resolve()), as_attachment=True,
                     download_name=path.name, mimetype="text/csv")


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🎵 Spotify Daily Logger — API Server")
    print("   Listening on http://localhost:8000\n")
    app.run(host="0.0.0.0", port=8000, debug=False)
