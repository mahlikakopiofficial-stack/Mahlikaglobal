# MAHLIKA Global

MAHLIKA Global is a local-first financial media monitoring and editorial workflow for cryptocurrency, forex reference data, and major financial news.

## Current features

- FastAPI dashboard for crypto prices and daily FX reference rates.
- RSS news collection with publisher attribution and source links.
- Topic-based relevance scoring for major financial headlines.
- Persistent SQLite news history and duplicate prevention.
- Scheduled news collection and up to three new major-news drafts per cycle by default.
- Social caption drafting with a persistent approve/reject queue.
- Branded portrait market and news graphics (1080 x 1350).
- Instagram Login publishing adapter for Creator/Business accounts, with confirmed publishing of approved drafts.
- Optional Instagram auto-publishing of approved drafts (disabled by default).
- Instagram long-lived token cache and renewal scheduler.
- YouTube Desktop OAuth helper and explicit-confirmation video upload (Unlisted by default).
- Windows setup scripts and GitHub Actions tests.

## Run on Windows

1. Install Python 3.11+.
2. Run scripts/setup_windows.bat.
3. Run scripts/start_windows.bat.
4. Open http://127.0.0.1:8000.

See docs/SETUP.md and docs/INTEGRATIONS.md.

## Important limitations

The app has not been installed or tested on the user's PC yet. Real social posting still needs official Meta/Google authorization, public HTTPS media hosting for Instagram, and verification against the user's actual accounts. The local news scheduler only creates reviewable drafts while the app is running.

YouTube uploads currently require a finished video supplied by the user; automatic video creation, scheduled YouTube posting, and YouTube Live control are not yet implemented. Continuous live streaming also needs an always-on computer or server and an encoder.

Crypto data availability and rate limits may vary. FX data is daily reference data, not a live broker quote. News scoring is a rules-based editorial filter and does not independently verify a headline. Content is general information only. No trading execution or individual buy/sell recommendations are included.

## Security

Never commit API keys, OAuth tokens, passwords, or .env files. The entire data/ folder is ignored by Git. Keep credentials only in local files and use the official platform authorization flows.
