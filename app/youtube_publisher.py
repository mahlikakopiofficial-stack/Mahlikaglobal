import asyncio
from datetime import datetime, timezone
from pathlib import Path
from .config import settings
from .content import market_caption, news_caption, market_narration, news_narration
from .graphics import create_market_card, create_news_card
from .sources import market_snapshot
from .storage import (get_draft, get_news_item, begin_publication,
                      finish_publication, list_approved_unpublished_drafts,
                      count_recent_publications)
from .video import create_vertical_video
from .voice import create_voiceover
from .youtube_client import upload_youtube_video

async def publish_one_youtube_draft(draft_id, confirm=False):
    if not confirm:
        raise RuntimeError("Confirm that this approved draft should be uploaded to YouTube.")
    draft = get_draft(draft_id)
    if not draft or draft.get("status") != "approved":
        raise RuntimeError("Only approved drafts can be uploaded to YouTube.")
    publication_id = begin_publication(draft_id, "youtube")
    if not publication_id:
        raise RuntimeError("This draft has already been submitted for YouTube publishing.")

    video_path = None
    voice_path = None
    try:
        if draft.get("news_id"):
            item = get_news_item(draft["news_id"])
            if not item:
                raise RuntimeError("The linked news item is no longer available.")
            image_path = create_news_card(item)
            title = "MAHLIKA News Brief | " + item.get("title", "Financial update")
            description = draft["caption"]
            narration_text = news_narration(item)
        else:
            snapshot = draft.get('payload') or await market_snapshot()
            image_path = create_market_card(snapshot)
            title = "MAHLIKA Market Update | " + datetime.now(timezone.utc).strftime("%Y-%m-%d")
            description = draft['caption']
            narration_text = market_narration(snapshot)

        if settings.voiceover_enabled:
            voice_path = Path("media") / "uploads" / ("mahlika_voice_" + str(draft_id) + ".wav")
            await asyncio.to_thread(create_voiceover, narration_text, voice_path)
        video_path = await asyncio.to_thread(
            create_vertical_video, image_path, settings.youtube_video_duration_seconds, voice_path
        )
        result = await asyncio.to_thread(
            upload_youtube_video, video_path, title[:100], description,
            settings.youtube_privacy_status
        )
        finish_publication(publication_id, "published", remote_id=result["video_id"])
        return {"status": "published", "platform": "youtube", "voiceover": bool(voice_path), **result}
    except Exception as exc:
        finish_publication(publication_id, "failed", error=str(exc)[:500])
        raise
    finally:
        if video_path:
            video_path.unlink(missing_ok=True)
        if voice_path:
            voice_path.unlink(missing_ok=True)

async def publish_approved_youtube_drafts():
    if not settings.auto_publish_youtube:
        return {"enabled": False, "published": 0}
    if not Path(settings.youtube_token_file).exists():
        return {"enabled": True, "published": 0, "reason": "YouTube OAuth token is not configured."}
    recent = count_recent_publications("youtube")
    capacity = max(settings.youtube_daily_publish_cap - recent, 0)
    if capacity <= 0:
        return {"enabled": True, "published": 0, "reason": "Configured 24-hour YouTube upload cap reached."}
    drafts = list_approved_unpublished_drafts(
        "youtube", min(capacity, settings.max_youtube_posts_per_cycle)
    )
    published = 0
    for draft in drafts:
        try:
            await publish_one_youtube_draft(draft["id"], confirm=True)
            published += 1
        except Exception:
            # Failure is recorded on the publication row. A separate manual review is required.
            continue
    return {
        "enabled": True,
        "published": published,
        "checked_at": datetime.now(timezone.utc).isoformat()
    }
