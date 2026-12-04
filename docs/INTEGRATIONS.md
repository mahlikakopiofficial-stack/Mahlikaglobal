# Official social integrations

All credentials stay on the Windows computer in local .env or ignored files under data/. Never paste tokens into chat, GitHub issues, screenshots, or source code. Keep automatic publishing disabled during setup.

## Instagram (Creator or Business)

This project uses Meta's Instagram Login API path (graph.instagram.com). It is intended for Instagram professional accounts (Creator or Business) and does not require linking a Facebook Page for this login path.

Setup checklist:
1. Create a Meta app using the Business app type and add the Instagram API with Instagram Login product.
2. Configure the permissions for this workflow: instagram_business_basic and instagram_business_content_publish.
3. Generate an Instagram User access token for the professional account. Use the long-lived token supplied by the Meta app flow.
4. Put the account ID and token in the local .env as INSTAGRAM_USER_ID and INSTAGRAM_ACCESS_TOKEN.
5. Configure PUBLIC_MEDIA_BASE_URL as the public HTTPS origin serving this app's /media/ folder.

**Public media is required.** Meta fetches the image from the URL supplied to the publishing endpoint. A server bound only to 127.0.0.1 is not reachable by Meta and cannot publish an image. Do not expose the local development server directly to the internet; use a properly deployed HTTPS media host with appropriate access controls.

Generated post cards are converted to JPEG before Instagram publishing. Drafts must be approved before manual publication. Automatic Instagram posting is disabled by default. To enable it only after all checks are complete, set AUTO_PUBLISH=true. The scheduler sends approved drafts only, at most one per cycle and no more than the configured rolling 24-hour cap (default 10). Do not enable unattended posting until you have reviewed several test posts.

The app stores a local token cache at data/instagram_token.json, ignored by Git. It checks long-lived token status and tries to renew it periodically when eligible. Meta's refresh endpoint requires a long-lived token to be at least 24 hours old and still unexpired. If renewal fails or the token expires, generate a new token in the Meta app and replace the local value. Never commit the token cache.

Meta may require additional app access/review depending on whose accounts the app serves.

## YouTube uploads and generated shorts

The project supports two YouTube upload paths:

- Manual upload: select a finished video file in the dashboard. The default visibility is Unlisted and the upload requires an explicit confirmation.
- Generated short: approve a market/news draft, then use the editorial queue's Create & upload YouTube video button. MAHLIKA renders a vertical MP4 with a branded graphic and optional local Windows text-to-speech narration. The spoken brand name is written as "Malika"; the graphic remains "MAHLIKA".

Narration uses pyttsx3 with a voice already installed on Windows. It does not send the script to a cloud voice provider. The preferred voice name is Zira by default, but Windows installations may expose different voice names. Change VOICE_NAME_HINT in the local .env to a voice installed on that PC. VOICE_RATE adjusts speech speed. Set VOICEOVER_ENABLED=false to produce a silent short. The app will report an error rather than quietly claim it generated narration if the local speech engine cannot create its WAV file.

The default generated short duration is at least 20 seconds and may be extended to fit the speech, up to 60 seconds. A short still uses a single static branded card with a blurred background; more advanced motion scenes and music are not included yet.

Automatic YouTube uploads are disabled by default. To enable only after testing, set AUTO_PUBLISH_YOUTUBE=true. The scheduler processes approved drafts only, creates one video per cycle by default, runs every 60 minutes by default, and caps successful uploads at three per rolling 24-hour period. The default privacy is Unlisted. The market graphic and caption use the stored market snapshot that was submitted for review.

Setup:
1. In Google Cloud, create a project and enable the YouTube Data API v3.
2. Configure the OAuth consent screen and create an OAuth client with application type Desktop app.
3. Download the OAuth client JSON and put it at data/google_client_secret.json on your PC.
4. Run scripts/connect_youtube.bat. A browser window opens for Google consent.
5. The authorized-user token is stored at data/youtube_token.json. It is ignored by Git.
6. In the dashboard, test with an Unlisted upload before considering automatic publishing.

The OAuth helper requests youtube.upload and youtube.force-ssl scopes. The latter is needed for Live broadcast/stream controls. The uploader refreshes Google OAuth credentials when needed. A new Google Cloud project may be subject to YouTube API verification/audit or upload restrictions; check the messages shown in your Google Cloud and YouTube accounts.

## YouTube Live broadcast setup

The dashboard can prepare an Unlisted or Private broadcast, create an RTMP stream, bind the stream to the broadcast, check encoder readiness, switch the broadcast live, and end the broadcast. Public Live events are disabled in this initial setup.

After preparing a broadcast, the dashboard displays the RTMP server address and stream key. Treat the stream key like a password. It is saved only in data/youtube_live_state.json, which is excluded from Git. Do not share it or put it in chat or source code.

**An encoder is still required.** The YouTube API creates the event and stream connection details; it does not generate or send the actual picture and sound. Use a compatible video encoder to send the MAHLIKA live programme to the RTMP server. The encoder computer must remain online. When YouTube reports the incoming stream as active, use the dashboard's Go Live control. End the event from the dashboard after stopping the encoder.

YouTube Live must already be enabled for the channel. Google may deny creation if the channel does not currently have live-streaming permission or the API project lacks required access. If creation is blocked, check YouTube channel Live settings and Google Cloud API access.

## Publishing safeguards

- AUTO_PUBLISH=false and AUTO_PUBLISH_YOUTUBE=false are the defaults.
- Manual Instagram publishing requires an approved draft and a confirmation.
- Automated Instagram and YouTube publishing only process approved drafts.
- Each draft/platform pair can only be submitted once by this release. Failed requests are logged and are not automatically retried, avoiding accidental duplicate posts after ambiguous network failures.
- YouTube uploads and Live controls require explicit confirmations; video uploads default to Unlisted.
- YouTube Live events are Unlisted or Private by default and require explicit confirmation before preparation, starting, and ending.
- No trading execution or individualized buy/sell recommendations are included.
