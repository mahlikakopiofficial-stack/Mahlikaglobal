# Official social integrations

All credentials stay on the Windows computer in local .env or ignored files under data/. Never paste tokens into chat, GitHub issues, screenshots, or source code. Keep automatic publishing disabled during setup.

## Instagram (Creator or Business)

This project uses Meta's Instagram Login API path (graph.instagram.com). It is intended for Instagram professional accounts (Creator or Business) and does not require linking a Facebook Page for this login path.

Setup checklist:
1. Create a Meta app using the Business app type and add the Instagram API with Instagram Login product.
2. Configure the permissions for this workflow: instagram_business_basic and instagram_business_content_publish.
3. Generate an Instagram User access token for the professional account. Use the long-lived token supplied by the Meta app flow.
4. Use the profile-check function in this project to verify the account and obtain its user_id.
5. Put the account ID and token in the local .env as INSTAGRAM_USER_ID and INSTAGRAM_ACCESS_TOKEN.
6. Configure PUBLIC_MEDIA_BASE_URL as the public HTTPS origin serving this app's /media/ folder.

**Public media is required.** Meta fetches the image from the URL supplied to the publishing endpoint. A server bound only to 127.0.0.1 is not reachable by Meta and cannot publish an image. Do not expose the local development server directly to the internet; use a properly deployed HTTPS host with appropriate access controls.

Generated post cards are converted to JPEG before Instagram publishing. Drafts must be approved before manual publication. Automatic Instagram posting is disabled by default. To enable it only after all checks are complete, set AUTO_PUBLISH=true. The scheduler sends approved drafts only, at most one per cycle and no more than the configured rolling 24-hour cap (default 10). Do not enable unattended posting until you have reviewed several test posts.

The app stores a local token cache at data/instagram_token.json, ignored by Git. It checks long-lived token status and tries to renew it periodically when eligible. Meta's refresh endpoint requires a long-lived token to be at least 24 hours old and still unexpired. If renewal fails or the token expires, generate a new token in the Meta app and replace the local value. Never commit the token cache.

Meta may require additional app access/review depending on whose accounts the app serves.

## YouTube video uploads

The project supports a user-confirmed video upload to the connected channel. It does not create narrated videos or schedule YouTube uploads automatically yet.

Setup:
1. In Google Cloud, create a project and enable the YouTube Data API v3.
2. Configure the OAuth consent screen and create an OAuth client with application type Desktop app.
3. Download the OAuth client JSON and put it at data/google_client_secret.json on your PC.
4. Run scripts/connect_youtube.bat. A browser window opens for Google consent.
5. The authorized-user token is stored at data/youtube_token.json. It is ignored by Git.
6. In the dashboard, use the YouTube video upload form. It requires a finished video file and explicit confirmation. The default visibility is Unlisted for testing.

The uploader uses the youtube.upload scope and refreshes Google OAuth credentials when needed. A new Google Cloud project may be subject to YouTube API verification/audit or upload restrictions; check the messages shown in your Google Cloud and YouTube accounts.

## YouTube Live

YouTube Live is not wired up in this version. A Live workflow needs the YouTube Live Streaming API to create a broadcast and stream, then an encoder to send the actual audio/video continuously. The encoder host must stay online for the stream duration. The current code only uploads finished videos.

## Publishing safeguards

- AUTO_PUBLISH=false is the default.
- Manual Instagram publishing requires an approved draft and a confirmation.
- Automated Instagram publishing only processes approved drafts.
- Each draft/platform pair can only be submitted once by this release. Failed requests are logged and are not automatically retried, avoiding accidental duplicate posts after ambiguous network failures.
- YouTube uploads require explicit confirmation and default to Unlisted.
- No trading execution or individualized buy/sell recommendations are included.
