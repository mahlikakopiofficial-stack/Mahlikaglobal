from datetime import datetime, timezone
from .config import settings
from .content import market_caption, news_caption
from .graphics import create_market_card, create_news_card
from .instagram_client import publish_instagram_image
from .instagram_tokens import get_instagram_access_token
from .sources import market_snapshot
from .storage import (list_approved_unpublished_drafts, begin_publication,
                      finish_publication, get_news_item)
from pathlib import Path

async def publish_approved_instagram_drafts():
    if not settings.auto_publish:
        return {"enabled": False, "published": 0}
    if not (get_instagram_access_token() and settings.instagram_user_id and
            settings.public_media_base_url.startswith("https://")):
        return {"enabled": True, "published": 0, "reason": "Instagram credentials or public media host are incomplete."}
    from .storage import count_recent_publications
    recent = count_recent_publications("instagram")
    capacity = max(settings.instagram_daily_publish_cap - recent, 0)
    if capacity <= 0:
        return {"enabled": True, "published": 0, "reason": "Configured 24-hour posting cap reached."}
    drafts = list_approved_unpublished_drafts("instagram", min(capacity, settings.max_instagram_posts_per_cycle))
    published = 0
    for draft in drafts:
        publication_id = begin_publication(draft["id"], "instagram")
        if not publication_id:
            continue
        try:
            if draft.get("news_id"):
                item = get_news_item(draft["news_id"])
                if not item:
                    raise RuntimeError("The linked news article is no longer available.")
                image_path = create_news_card(item)
                caption = draft["caption"]
            else:
                snapshot = draft.get('payload') or await market_snapshot()
                image_path = create_market_card(snapshot)
                caption = draft['caption']
            result = await publish_instagram_image(image_path, caption)
            finish_publication(publication_id, "published", remote_id=result["media_id"])
            published += 1
        except Exception as exc:
            finish_publication(publication_id, "failed", error=str(exc)[:500])
    return {"enabled": True, "published": published,
            "checked_at": datetime.now(timezone.utc).isoformat()}
