"""
Spotify OAuth Setup Helper
Run this once to get your refresh token.

Usage:
  1. Set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET in your .env
  2. Run: python setup_oauth.py
  3. Visit the URL printed, authorize, paste the redirect URL
  4. Copy the refresh_token into your .env
"""

import os
import sys
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import requests
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID     = os.getenv("SPOTIFY_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET", "")
REDIRECT_URI  = "https://devmizu.tech/callback"
SCOPES        = "user-read-recently-played user-top-read"

received_code = None

def extract_code_from_redirect(pasted_url: str) -> str:
    """Pull the authorization code out of the pasted redirect URL."""
    parsed = urlparse(pasted_url.strip())
    params = parse_qs(parsed.query)
    if "error" in params:
        raise ValueError(f"Spotify returned an error: {params['error'][0]}")
    if "code" not in params:
        raise ValueError("No 'code' parameter found in the URL. Did you paste the full redirect URL?")
    return params["code"][0]
 

class OAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global received_code
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        if "code" in params:
            received_code = params["code"][0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"<h1>Authorization successful! You can close this tab.</h1>")
        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"<h1>Authorization failed.</h1>")

    def log_message(self, *args):
        pass  # silence server logs


def main():
    if not CLIENT_ID or not CLIENT_SECRET:
        print("❌ Missing SPOTIFY_CLIENT_ID or SPOTIFY_CLIENT_SECRET in .env")
        sys.exit(1)

    auth_url = (
        f"https://accounts.spotify.com/authorize"
        f"?client_id={CLIENT_ID}"
        f"&response_type=code"
        f"&redirect_uri={REDIRECT_URI}"
        f"&scope={SCOPES.replace(' ', '%20')}"
    )

    print(f"\n🎵 Spotify OAuth Setup\n")
    print(f"Opening browser for authorization...")
    webbrowser.open(auth_url)
    print(f"\nIf browser didn't open, visit:\n{auth_url}\n")

    pasted = input("Step 3 — Paste the full redirect URL here and press Enter:\n> ").strip()

    try:
        code = extract_code_from_redirect(pasted)
    except ValueError as e:
        print(f"\n❌ {e}")
        sys.exit(1)

    resp = requests.post(
        "https://accounts.spotify.com/api/token",
        data={
            "grant_type":   "authorization_code",
            "code":         code,
            "redirect_uri": REDIRECT_URI,
        },
        auth=(CLIENT_ID, CLIENT_SECRET),
        timeout=10,
    )
    resp.raise_for_status()
    tokens = resp.json()

    refresh_token = tokens.get("refresh_token", "")
    access_token  = tokens.get("access_token", "")

    print(f"\n✅ Authorization successful!\n")
    print(f"ACCESS_TOKEN (expires in 1hr):\n{access_token}\n")
    print(f"REFRESH_TOKEN (save this permanently):\n{refresh_token}\n")
    print("Add to your .env file:")
    print(f'SPOTIFY_REFRESH_TOKEN="{refresh_token}"')


if __name__ == "__main__":
    main()
