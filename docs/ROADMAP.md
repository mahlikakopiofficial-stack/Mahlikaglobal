# MAHLIKA Global roadmap

## Implemented foundation

- [x] FastAPI local dashboard
- [x] Public crypto price feed
- [x] Daily FX reference rates, clearly labeled as non-live
- [x] RSS news aggregation with source links
- [x] Topic-based major-news relevance scoring
- [x] Persistent SQLite news history and URL/title deduplication
- [x] Scheduled news collection and draft creation
- [x] Market and news caption generation
- [x] SQLite editorial draft queue with approve/reject workflow
- [x] Approved market snapshot stored with draft for consistent captions and graphics
- [x] Dashboard automation status and news draft actions
- [x] Publication history with remote IDs and failure messages
- [x] Branded 1080 x 1350 market/news graphic generation
- [x] Short vertical MP4 rendering from approved graphics
- [x] Local Windows text-to-speech narration for generated shorts
- [x] Instagram Login publishing adapter and account check
- [x] Instagram approved-draft manual publish with confirmation
- [x] Opt-in Instagram auto-publisher with per-cycle and rolling daily caps
- [x] Local Instagram long-lived token cache and scheduled renewal attempts
- [x] YouTube OAuth Desktop authorization helper
- [x] Explicit-confirmation YouTube video upload (Unlisted by default)
- [x] Manual generated-short upload for approved drafts
- [x] Opt-in scheduled YouTube upload for approved drafts with per-cycle and daily caps
- [x] YouTube Live broadcast and RTMP stream creation/binding
- [x] YouTube Live status, Go Live, and End broadcast controls
- [x] Local-only storage for YouTube Live stream details
- [x] GitHub Actions tests

## Remaining implementation and deployment work

- [ ] Run the full project locally on the target Windows PC and verify real feeds
- [ ] Configure Meta app/account permissions and verify Instagram access
- [ ] Deploy a secure public HTTPS media host for Instagram images
- [ ] Verify live Instagram publishing on a test post
- [ ] Configure YouTube OAuth on the user's PC and verify an Unlisted upload
- [ ] Test YouTube generated short uploads on an Unlisted event
- [ ] Add richer motion scenes, subtitles, and music options
- [ ] Add a built-in live encoder/programme generator and always-on stream supervision
- [ ] Add operational alerts, retention controls, and a deployment backup guide
- [ ] Add richer news scoring and review rules with human editorial checks

Publishing is not production-ready until platform credentials, required access, public media hosting, and real-account tests are completed. Live controls do not encode or transmit audio/video themselves. No trade execution or individualized buy/sell recommendations.
