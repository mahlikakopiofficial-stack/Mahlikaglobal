# Social publishing integrations

Publishing is deliberately disabled by default. Do not paste secrets into chat, GitHub issues, source files, or screenshots.

## Instagram
Requires an eligible Instagram professional account, linked Facebook Page, Meta app setup, and relevant Instagram Graph API permissions. Media publishing also requires a publicly reachable media URL. This starter does not pretend publishing is connected.

## Facebook
Automated publishing targets a Facebook Page, not a personal profile. Configure Page ID, Page access token, and approved permissions only after completing Meta's official authorization flow.

## YouTube
Requires Google OAuth consent and YouTube Data API access. A refresh token must be stored locally in `.env`. Uploading videos and starting live broadcasts are separate workflows; a continuous stream needs a computer or server that stays online.

## Current implementation
The API exposes connection status and safe draft generation. Platform publish functions fail closed until proper adapters and credentials are implemented and tested. Never enable automatic publishing before reviewing drafts, account permissions, and platform policies.
