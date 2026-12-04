# MAHLIKA Global

MAHLIKA Global is a local-first financial media monitoring and editorial workflow for cryptocurrency, forex reference data, and major financial news.

## Current features
- FastAPI dashboard for crypto prices and daily FX reference rates.
- RSS news collection with publisher attribution and source links.
- Social caption drafting for market and news updates.
- Persistent SQLite editorial queue with approve/reject review states.
- Windows setup and launch scripts.
- GitHub Actions test workflow.

## Run on Windows
1. Install Python 3.11+.
2. Run `scripts/setup_windows.bat`.
3. Run `scripts/start_windows.bat`.
4. Open http://127.0.0.1:8000.

See [docs/SETUP.md](docs/SETUP.md) and [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

## Important limitations
Social publishing is not connected yet. Meta and YouTube require official OAuth, permissions, and account configuration. Publishing remains disabled by default. GitHub Actions is for tests and short jobs, not continuous YouTube Live hosting. A continuous stream needs an always-on local machine or server.

Crypto data availability and rate limits may vary. FX data is a daily reference rate, not a live broker quote. Content is general information only, not financial advice. No trade execution is included.

## Security
Never commit API keys, OAuth tokens, passwords, or `.env` files. Keep secrets only in your local environment.
