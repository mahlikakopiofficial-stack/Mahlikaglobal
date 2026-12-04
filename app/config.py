from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = 'MAHLIKA Global'
    app_env: str = 'development'
    host: str = '127.0.0.1'
    port: int = 8000
    database_path: str = 'data/mahlika.db'
    refresh_interval_seconds: int = 300
    news_max_items: int = 30
    news_refresh_minutes: int = 15
    news_cache_seconds: int = 300
    scheduled_news_enabled: bool = True
    max_news_drafts_per_cycle: int = 3
    coingecko_base_url: str = 'https://api.coingecko.com/api/v3'
    frankfurter_base_url: str = 'https://api.frankfurter.app'
    instagram_graph_version: str = 'v27.0'
    instagram_user_id: str = ''
    instagram_access_token: str = ''
    instagram_token_file: str = 'data/instagram_token.json'
    public_media_base_url: str = ''
    youtube_client_secrets_file: str = 'data/google_client_secret.json'
    youtube_token_file: str = 'data/youtube_token.json'
    youtube_live_state_file: str = 'data/youtube_live_state.json'
    youtube_privacy_status: str = 'unlisted'
    auto_publish_youtube: bool = False
    youtube_publish_interval_minutes: int = 60
    youtube_daily_publish_cap: int = 3
    max_youtube_posts_per_cycle: int = 1
    youtube_video_duration_seconds: int = 20
    voiceover_enabled: bool = True
    voice_name_hint: str = 'Zira'
    voice_rate: int = 165
    auto_publish: bool = False
    publish_interval_minutes: int = 5
    instagram_daily_publish_cap: int = 10
    max_instagram_posts_per_cycle: int = 1
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

settings = Settings()
