import requests
import webbrowser
import secrets
from getpass import getpass
from urllib.parse import urlencode, urlparse, parse_qs

# Spotify application credentials
CLIENT_ID = input("Spotify Client ID: ").strip()
CLIENT_SECRET = getpass("Spotify Client Secret: ").strip()

REDIRECT_URI = "http://127.0.0.1:8888/callback"
SCOPE = "user-read-recently-played"

# Generate authorization URL
state = secrets.token_urlsafe(32)

params = {
    "client_id": CLIENT_ID,
    "response_type": "code",
    "redirect_uri": REDIRECT_URI,
    "scope": SCOPE,
    "state": state,
    "show_dialog": "true"
}

auth_url = (
    "https://accounts.spotify.com/authorize?"
    + urlencode(params)
)

# Open Spotify authorization page
webbrowser.open(auth_url)

print("\nAuthorize the application in your browser.")
print("Your browser may display a connection error afterward.")
print("This is expected. Copy the full URL from the address bar.")

redirected_url = input("\nPaste redirected URL: ").strip()

# Extract authorization code
query = parse_qs(urlparse(redirected_url).query)

if query.get("state", [None])[0] != state:
    raise ValueError("Authorization state mismatch.")

if "code" not in query:
    raise ValueError("No authorization code received.")

code = query["code"][0]

# Exchange authorization code for tokens
response = requests.post(
    "https://accounts.spotify.com/api/token",
    auth=(CLIENT_ID, CLIENT_SECRET),
    data={
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI
    },
    timeout=30
)

if not response.ok:
    print(response.text)
    response.raise_for_status()

tokens = response.json()

print("\nNew Spotify Refresh Token:\n")
print(tokens["refresh_token"])

print("\nAuthorized scopes:", tokens.get("scope"))
