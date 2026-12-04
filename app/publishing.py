from pathlib import Path
from .config import settings
from .instagram_tokens import get_instagram_access_token, instagram_token_status

def connection_status():
    instagram_token = bool(get_instagram_access_token())
    instagram_status = instagram_token_status()
    instagram_id = bool(settings.instagram_user_id)
    public_media = settings.public_media_base_url.startswith("https://")
    youtube_token = Path(settings.youtube_token_file).exists()
    youtube_client = Path(settings.youtube_client_secrets_file).exists()
    return {
        "instagram_login_token": instagram_token,
        "instagram_token_status": instagram_status.get("status", "not_configured"),
        "instagram_token_days_remaining": instagram_status.get("days_remaining"),
        "instagram_account_id": instagram_id,
        "instagram_public_media_host": public_media,
        "instagram_ready_to_publish": instagram_token and instagram_id and public_media,
        "youtube_oauth_client_file": youtube_client,
        "youtube_authorized": youtube_token,
        "youtube_ready_to_upload": youtube_token,
        "automatic_youtube_publishing": bool(settings.auto_publish_youtube),
        "automatic_instagram_publishing": bool(settings.auto_publish),
        "note": "Instagram uses Instagram Login for a Creator/Business account. Instagram images need a public HTTPS media URL. YouTube uploads use a local OAuth token. YouTube Live event controls are included; a separate encoder is required to send video and audio."
    }
