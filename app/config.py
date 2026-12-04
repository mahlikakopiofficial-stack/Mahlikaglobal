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
    scheduled_news_enabled: bool = True
    max_news_drafts_per_cycle: int = 3
    coingecko_base_url: str = 'https://api.coingecko.com/api/v3'
    frankfurter_base_url: str = 'https://api.frankfurter.app'
    meta_graph_version: str = 'v22.0'
    meta_page_id: str = ''
    meta_page_access_token: str = ''
    instagram_user_id: str = ''
    instagram_access_token: str = ''
    youtube_client_id: str = ''
    youtube_client_secret: str = ''
    youtube_refresh_token: str = ''
    youtube_channel_id: str = ''
    auto_publish: bool = False
    publish_interval_minutes: int = 60
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

settings = Settings()
