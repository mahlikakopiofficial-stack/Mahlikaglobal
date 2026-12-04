# MAHLIKA Global

MAHLIKA Global is a local-first financial media monitoring and editorial workflow for cryptocurrency, forex reference data, and major financial news.

## Current features
- FastAPI dashboard for crypto prices and daily FX reference rates.
- RSS news collection with publisher attribution and source links.
- Topic-based relevance scoring to surface major financial headlines.
- Persistent SQLite news history and duplicate prevention.
- Scheduled news collection and up to three new major-news drafts per cycle by default.
- Market and news caption drafting with a persistent approve/reject queue.
- Windows setup and launch scripts.
- GitHub Actions tests.

## Run on Windows
1. Install Python 3.11+.
2. Run `scripts/setup_windows.bat`.
3. Run `scripts/start_windows.bat`.
4. Open http://127.0.0.1:8000.

See [docs/SETUP.md](docs/SETUP.md) and [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

## Important limitations
Social publishing is not connected yet. Meta and YouTube require official OAuth, permissions, and account configuration. Publishing remains disabled by default. The local news scheduler only creates reviewable drafts while the app is running. GitHub Actions is for tests and short jobs, not continuous YouTube Live hosting. A continuous stream needs an always-on local machine or server.

Crypto data availability and rate limits may vary. FX data is daily reference data, not a live broker quote. News scoring is a rules-based editorial filter and does not independently verify a headline. Content is general information only. No trading execution or individual buy/sell recommendations are included.

## Security
Never commit API keys, OAuth tokens, passwords, or `.env` files. Keep secrets only in your local environment.
