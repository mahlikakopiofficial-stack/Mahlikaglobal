from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from app.config import settings
from app.youtube_client import YOUTUBE_UPLOAD_SCOPE

def main():
    client_file = Path(settings.youtube_client_secrets_file)
    token_file = Path(settings.youtube_token_file)
    if not client_file.exists():
        print("Missing Google OAuth Desktop client JSON.")
        print(f"Place the downloaded file here: {client_file}")
        print("Enable the YouTube Data API v3 and create an OAuth client with application type Desktop app.")
        return 1
    flow = InstalledAppFlow.from_client_secrets_file(str(client_file), scopes=[YOUTUBE_UPLOAD_SCOPE])
    credentials = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    token_file.parent.mkdir(parents=True, exist_ok=True)
    token_file.write_text(credentials.to_json(), encoding="utf-8")
    print("YouTube authorization saved locally. No token was added to GitHub.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
