# Windows setup

1. Install Python 3.11 or newer.
2. Download or clone this repository.
3. Double-click scripts/setup_windows.bat.
4. Double-click scripts/start_windows.bat.
5. Open http://127.0.0.1:8000.

The first run creates a local .env file. Keep it private. The dashboard uses public data endpoints and does not need API keys for its initial read-only features.

## Data refresh and news automation

- Crypto and FX requests are cached locally for five minutes by default (REFRESH_INTERVAL_SECONDS=300).
- News RSS feeds are cached locally for five minutes by default (NEWS_CACHE_SECONDS=300).
- The background scheduler checks configured news RSS feeds every 15 minutes by default, scores headline relevance, stores previously seen items in SQLite, and creates up to three new major-news drafts per cycle. Drafts remain in the editorial review queue. This scheduler runs only while the local app is running.

Set SCHEDULED_NEWS_ENABLED=false in .env to pause the scheduled news collector. Set NEWS_REFRESH_MINUTES to adjust the interval and MAX_NEWS_DRAFTS_PER_CYCLE to change the per-cycle queue limit.

## Social account setup

See INTEGRATIONS.md for complete Instagram Login and YouTube OAuth instructions.

- Instagram needs a Creator/Business account, a Meta Business app with Instagram Login permissions, a token and account ID, and a public HTTPS media host. Localhost alone cannot be reached by Meta.
- YouTube requires a Google OAuth Desktop client JSON file and a one-time browser authorization. Run scripts/connect_youtube.bat. The current authorization includes video upload and Live broadcast management permissions.
- Narration uses a local Windows speech voice. The default preference is Zira. Change VOICE_NAME_HINT in .env to a voice installed on your PC, or set VOICEOVER_ENABLED=false to create silent shorts.
- Credentials and local tokens are saved under data/ or in .env. The entire data/ folder is excluded from Git.

YouTube and Instagram automatic publishing are both disabled by default. Do not set AUTO_PUBLISH or AUTO_PUBLISH_YOUTUBE to true until the relevant account connections and Unlisted test publishing have been verified. YouTube automatic publishing only uploads drafts that you have approved.

## Data notes

- Crypto: CoinGecko public API; availability and rate limits may vary.
- FX: Frankfurter / ECB daily reference-rate data; these are not live broker quotes.
- News: RSS feeds, with publisher/source links retained. Reuters headlines are sourced through a Reuters-only Google News RSS search, not from a Reuters-operated public RSS endpoint. Headline scoring is a simple topic-based editorial filter, not a guarantee of importance or accuracy.
