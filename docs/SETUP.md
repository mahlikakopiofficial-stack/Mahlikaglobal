# Windows setup

1. Install Python 3.11 or newer.
2. Download or clone this repository.
3. Double-click `scripts/setup_windows.bat`.
4. Double-click `scripts/start_windows.bat`.
5. Open http://127.0.0.1:8000.

The first run creates a local `.env` file. Keep it private. The dashboard uses public data endpoints and does not need API keys for its initial read-only features.

## News automation
The local scheduler checks configured news RSS feeds every 15 minutes by default, scores headline relevance, stores previously seen items in SQLite, and creates up to three new major-news drafts per cycle. Drafts remain in the editorial review queue. This scheduler runs only while the local app is running.

Set `SCHEDULED_NEWS_ENABLED=false` in `.env` to pause the scheduled news collector. Set `NEWS_REFRESH_MINUTES` to adjust the interval and `MAX_NEWS_DRAFTS_PER_CYCLE` to change the per-cycle queue limit.

## Data notes
- Crypto: CoinGecko public API; availability and rate limits may vary.
- FX: Frankfurter / ECB daily reference-rate data; these are not live broker quotes.
- News: RSS feeds, with publisher/source links retained. Headline scoring is a simple topic-based editorial filter, not a guarantee of importance or accuracy.
