from datetime import datetime, timezone
from .sources import major_news
from .storage import ingest_news_items, get_news_item, create_news_draft_once
from .content import news_caption
from .config import settings

async def scheduled_news_cycle():
    """Collect feeds and queue a small number of new major-news drafts for review."""
    items = await major_news(limit=max(settings.news_max_items * 4, 80))
    inserted_ids = ingest_news_items(items)
    created = 0
    for news_id in inserted_ids:
        if created >= settings.max_news_drafts_per_cycle:
            break
        item = get_news_item(news_id)
        if not item or not item.get("is_major"):
            continue
        if create_news_draft_once(news_id, news_caption(item)):
            created += 1
    return {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "fetched": len(items),
        "new_items": len(inserted_ids),
        "drafts_created": created
    }
