# MAHLIKA Global

MAHLIKA Global is a local-first financial media monitoring and editorial workflow for cryptocurrency, forex reference data, and major financial news.

## Current features

- FastAPI dashboard for crypto prices and daily FX reference rates.
- RSS news collection with publisher attribution and source links; Reuters results are retrieved through a Reuters-only Google News RSS search.
- Topic-based relevance scoring for major financial headlines.
- Persistent SQLite news history and duplicate prevention.
- Scheduled news collection and up to three new major-news drafts per cycle by default.
- Five-minute local cache for public market and news requests to reduce unnecessary feed/API traffic.
- Social caption drafting with a persistent approve/reject queue.
- Publication history showing platform status, remote IDs, and error details.
- Branded portrait market and news graphics (1080 x 1350).
- Local Windows text-to-speech narration for generated vertical MP4 shorts.
- Instagram Login publishing adapter for Creator/Business accounts, with confirmed publishing of approved drafts.
- Optional Instagram auto-publishing of approved drafts (disabled by default).
- Instagram long-lived token cache and renewal scheduler.
- YouTube Desktop OAuth helper and explicit-confirmation video upload (Unlisted by default).
- Generated narrated vertical shorts and approved-draft YouTube uploads.
- Optional scheduled YouTube auto-publishing of approved drafts (disabled by default, Unlisted by default).
- YouTube Live session creation, RTMP stream binding, readiness check, Go Live, and End controls.
- Windows setup scripts and GitHub Actions tests.

## Run on Windows

1. Install Python 3.11+.
2. Run scripts/setup_windows.bat.
3. Run scripts/start_windows.bat.
4. Open http://127.0.0.1:8000.

See docs/SETUP.md and docs/INTEGRATIONS.md.

## Important limitations

The app has not been installed or tested on the user's PC yet. Real Instagram posting still needs official Meta authorization and public HTTPS media hosting. Instagram automatic publishing is opt-in and will only process approved drafts.

Generated shorts use one branded still graphic with a blurred background and the locally installed Windows text-to-speech voice. They are narrated, but do not yet include motion scenes or music. YouTube upload automation requires Google OAuth and explicit approval of each draft. The default upload visibility is Unlisted. YouTube Live controls create and manage the event and RTMP stream, but an external encoder must send the live audio/video. The stream key is sensitive and stays in a local ignored file. The encoder computer must stay online.

Crypto data availability and rate limits may vary. FX data is daily reference data, not a live broker quote. News scoring is a rules-based editorial filter and does not independently verify a headline. Content is general information only. No trading execution or individual buy/sell recommendations are included.

## Security

Never commit API keys, OAuth tokens, passwords, or .env files. The entire data/ folder is ignored by Git. Keep credentials only in local files and use the official platform authorization flows. The dashboard defaults to localhost; do not expose it as a public website without adding strong authentication and access controls.
