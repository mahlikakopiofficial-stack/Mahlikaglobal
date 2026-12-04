from pathlib import Path
import mimetypes
from .config import settings

YOUTUBE_UPLOAD_SCOPE = "https://www.googleapis.com/auth/youtube.upload"
YOUTUBE_LIVE_SCOPE = "https://www.googleapis.com/auth/youtube.force-ssl"
YOUTUBE_SCOPES = [YOUTUBE_UPLOAD_SCOPE, YOUTUBE_LIVE_SCOPE]

def upload_youtube_video(video_path, title, description="", privacy_status=None):
    """Upload one local video using a user-authorized YouTube OAuth token."""
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError as exc:
        raise RuntimeError("YouTube libraries are missing. Run scripts/setup_windows.bat again.") from exc

    token_path = Path(settings.youtube_token_file)
    if not token_path.exists():
        raise RuntimeError("YouTube is not connected. Add your OAuth Desktop client file and run scripts/connect_youtube.bat.")
    credentials = Credentials.from_authorized_user_file(str(token_path), YOUTUBE_SCOPES)
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(credentials.to_json(), encoding="utf-8")
    if not credentials.valid:
        raise RuntimeError("YouTube authorization expired. Run scripts/connect_youtube.bat again.")

    path = Path(video_path)
    if not path.is_file():
        raise RuntimeError("The selected video file was not found.")
    privacy = privacy_status or settings.youtube_privacy_status
    if privacy not in {"private", "unlisted", "public"}:
        raise RuntimeError("YouTube privacy must be private, unlisted, or public.")

    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title[:100], "description": description[:5000], "categoryId": "25"},
            "status": {"privacyStatus": privacy}
        },
        media_body=MediaFileUpload(str(path), mimetype=mimetypes.guess_type(str(path))[0] or "application/octet-stream", chunksize=8 * 1024 * 1024, resumable=True)
    )
    response = None
    while response is None:
        _, response = request.next_chunk()
    video_id = response.get("id")
    if not video_id:
        raise RuntimeError("YouTube completed the upload but did not return a video ID.")
    return {"video_id": video_id, "url": f"https://www.youtube.com/watch?v={video_id}", "privacy_status": privacy}
