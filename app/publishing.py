from .config import settings

def connection_status():
    return {'facebook_page': bool(settings.meta_page_id and settings.meta_page_access_token),
            'instagram': bool(settings.instagram_user_id and settings.instagram_access_token),
            'youtube': bool(settings.youtube_client_id and settings.youtube_client_secret and settings.youtube_refresh_token),
            'automatic_publishing': bool(settings.auto_publish),
            'note': 'Publishing stays disabled until official platform credentials and permissions are configured.'}

async def publish_instagram(caption: str, image_url: str):
    raise RuntimeError('Instagram publishing is not enabled. Configure an eligible professional account, linked Page, and approved Meta Graph API access first.')

async def publish_facebook_page(message: str):
    raise RuntimeError('Facebook Page publishing is not enabled. Configure Page access and approved Meta Graph API permissions first.')

async def publish_youtube_video(title: str, description: str, video_path: str):
    raise RuntimeError('YouTube publishing is not enabled. Complete YouTube OAuth and configure channel permissions first.')
