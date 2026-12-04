# Windows setup

1. Install Python 3.11 or newer.
2. Download or clone this repository.
3. Double-click `scripts/setup_windows.bat`.
4. Double-click `scripts/start_windows.bat`.
5. Open http://127.0.0.1:8000.

The first run creates a local `.env` file. Keep it private. The dashboard uses public data endpoints and does not need API keys for its initial read-only features.

## Data notes
- Crypto: CoinGecko public API; availability and rate limits may vary.
- FX: Frankfurter daily reference rates; these are not live trading quotes.
- News: RSS feeds, with publisher/source links retained. Feed availability can change.
