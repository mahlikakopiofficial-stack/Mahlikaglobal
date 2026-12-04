import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from .config import settings
from .sources import market_snapshot, major_news
from .content import market_caption, news_caption
from .publishing import connection_status
from .storage import (init_db, create_draft, list_drafts, review_draft,
                      ingest_news_items, list_major_news, get_news_item,
                      create_news_draft_once, get_draft, begin_publication,
                      finish_publication, list_publications)
from .scheduler import scheduled_news_cycle
from .publisher_scheduler import publish_approved_instagram_drafts
from .graphics import create_market_card, create_news_card
from .instagram_client import instagram_profile, publish_instagram_image
from .instagram_tokens import instagram_token_status, refresh_instagram_access_token
from .youtube_client import upload_youtube_video
from .youtube_publisher import publish_one_youtube_draft, publish_approved_youtube_drafts
from .youtube_live import prepare_live_session, live_session_status, go_live, end_live

scheduler = AsyncIOScheduler(timezone='UTC')
MEDIA_DIR = Path('media')
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR = MEDIA_DIR / 'uploads'
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    if settings.scheduled_news_enabled:
        scheduler.add_job(scheduled_news_cycle, 'interval',
                          minutes=settings.news_refresh_minutes,
                          id='news_collection_and_draft_queue',
                          max_instances=1, coalesce=True,
                          next_run_time=datetime.now(timezone.utc))
    if settings.instagram_access_token or Path(settings.instagram_token_file).exists():
        scheduler.add_job(refresh_instagram_access_token, 'interval', hours=12,
                          id='instagram_token_maintenance', max_instances=1, coalesce=True,
                          next_run_time=datetime.now(timezone.utc))
    if settings.auto_publish_youtube:
        scheduler.add_job(publish_approved_youtube_drafts, 'interval',
                          minutes=settings.youtube_publish_interval_minutes,
                          id='youtube_approved_draft_publisher',
                          max_instances=1, coalesce=True)
    if settings.auto_publish:
        scheduler.add_job(publish_approved_instagram_drafts, 'interval',
                          minutes=settings.publish_interval_minutes,
                          id='instagram_approved_draft_publisher',
                          max_instances=1, coalesce=True)
    if settings.scheduled_news_enabled or settings.auto_publish or settings.auto_publish_youtube or settings.instagram_access_token or Path(settings.instagram_token_file).exists():
        scheduler.start()
    yield
    if scheduler.running:
        scheduler.shutdown(wait=False)

app = FastAPI(title=settings.app_name, version="0.5.0", lifespan=lifespan)
app.mount('/static', StaticFiles(directory='app/static'), name='static')
app.mount('/media', StaticFiles(directory=str(MEDIA_DIR)), name='media')

class ReviewRequest(BaseModel):
    approve: bool

class PublishConfirmation(BaseModel):
    confirm: bool = False

class LiveSessionRequest(BaseModel):
    title: str
    description: str = ''
    privacy_status: str = 'unlisted'
    confirm: bool = False

@app.get('/', response_class=HTMLResponse)
async def home():
    with open('app/static/index.html', encoding='utf-8') as f:
        return f.read()

@app.get('/api/health')
async def health():
    return {'status': 'ok', 'app': settings.app_name, 'version': '0.5.0'}

@app.get('/api/market')
async def market():
    return await market_snapshot()

@app.get('/api/news')
async def news():
    fetched = await major_news(limit=max(settings.news_max_items * 4, 80))
    inserted = ingest_news_items(fetched)
    return {'items': list_major_news(), 'fetched_items': len(fetched),
            'new_items': len(inserted), 'filter': 'major financial headlines'}

@app.get('/api/publishing')
async def publishing():
    return connection_status()

@app.get('/api/instagram/token-status')
async def instagram_access_token_status():
    return instagram_token_status()

@app.post('/api/instagram/refresh-token')
async def instagram_refresh_token():
    return await refresh_instagram_access_token(force=True)

@app.get('/api/instagram/profile')
async def instagram_account_profile():
    try:
        return await instagram_profile()
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.get('/api/automation')
async def automation():
    return {'scheduled_news_enabled': settings.scheduled_news_enabled,
            'news_refresh_minutes': settings.news_refresh_minutes,
            'news_cache_seconds': settings.news_cache_seconds,
            'max_news_drafts_per_cycle': settings.max_news_drafts_per_cycle,
            'scheduler_running': scheduler.running,
            'automatic_instagram_publishing': settings.auto_publish,
            'publish_interval_minutes': settings.publish_interval_minutes,
            'instagram_daily_publish_cap': settings.instagram_daily_publish_cap,
            'automatic_youtube_publishing': settings.auto_publish_youtube,
            'youtube_publish_interval_minutes': settings.youtube_publish_interval_minutes,
            'youtube_daily_publish_cap': settings.youtube_daily_publish_cap,
            'youtube_video_duration_seconds': settings.youtube_video_duration_seconds,
            'voiceover_enabled': settings.voiceover_enabled,
            'voice_name_hint': settings.voice_name_hint,
            'voice_rate': settings.voice_rate,
            'note': 'Scheduled collection creates drafts for review. Instagram auto-publishing is opt-in and only sends approved drafts. YouTube video upload can be manual or opt-in for approved drafts; Live controls need an external encoder.'}


@app.get('/api/publications')
async def publications(limit: int = 50):
    return {'items': list_publications(limit)}

@app.get('/api/draft')
async def draft():
    snapshot = await market_snapshot()
    return {'caption': market_caption(snapshot), 'status': 'draft_only'}

@app.post('/api/drafts')
async def save_market_draft():
    snapshot = await market_snapshot()
    caption = market_caption(snapshot)
    draft_id = create_draft(caption, kind='market', payload=snapshot)
    return {'id': draft_id, 'status': 'pending_review', 'caption': caption}

@app.post('/api/drafts/news/item/{news_id}')
async def save_news_draft_by_id(news_id: int):
    item = get_news_item(news_id)
    if not item or not item.get('is_major'):
        raise HTTPException(status_code=404, detail='Major news item not found')
    draft_id = create_news_draft_once(news_id, news_caption(item))
    if not draft_id:
        raise HTTPException(status_code=409, detail='A draft has already been created for this headline')
    return {'id': draft_id, 'status': 'pending_review'}

@app.post('/api/drafts/news/{news_index}')
async def save_news_draft(news_index: int):
    fetched = await major_news(limit=max(settings.news_max_items * 4, 80))
    ingest_news_items(fetched)
    items = list_major_news()
    if news_index < 0 or news_index >= len(items):
        raise HTTPException(status_code=404, detail='News item not found')
    item = items[news_index]
    draft_id = create_news_draft_once(item['id'], news_caption(item))
    if not draft_id:
        raise HTTPException(status_code=409, detail='A draft has already been created for this headline')
    return {'id': draft_id, 'status': 'pending_review'}

@app.get('/api/drafts')
async def drafts():
    return {'items': list_drafts()}

@app.post('/api/drafts/{draft_id}/review')
async def review(draft_id: int, request: ReviewRequest):
    if not review_draft(draft_id, request.approve):
        raise HTTPException(status_code=404, detail='Pending draft not found')
    return {'id': draft_id, 'status': 'approved' if request.approve else 'rejected'}

@app.post('/api/cards/market')
async def generate_market_card_endpoint():
    path = create_market_card(await market_snapshot())
    return {'url': '/media/' + path.name, 'filename': path.name, 'format': '1080x1350 PNG'}

@app.post('/api/cards/news/item/{news_id}')
async def generate_news_card_endpoint(news_id: int):
    item = get_news_item(news_id)
    if not item or not item.get('is_major'):
        raise HTTPException(status_code=404, detail='Major news item not found')
    path = create_news_card(item)
    return {'url': '/media/' + path.name, 'filename': path.name, 'format': '1080x1350 PNG'}

@app.post('/api/publish/instagram/drafts/{draft_id}')
async def publish_approved_instagram_draft(draft_id: int, request: PublishConfirmation):
    if not request.confirm:
        raise HTTPException(status_code=400, detail='Confirm that this approved draft should be published to Instagram.')
    draft = get_draft(draft_id)
    if not draft or draft.get('status') != 'approved':
        raise HTTPException(status_code=409, detail='Only approved drafts can be published.')
    publication_id = begin_publication(draft_id, 'instagram')
    if not publication_id:
        raise HTTPException(status_code=409, detail='This draft has already been submitted for Instagram publishing.')
    try:
        if draft.get('news_id'):
            item = get_news_item(draft['news_id'])
            if not item:
                raise RuntimeError('The linked news article is no longer available.')
            image_path = create_news_card(item)
        else:
            snapshot = draft.get('payload') or await market_snapshot()
            image_path = create_market_card(snapshot)
        result = await publish_instagram_image(image_path, draft['caption'])
        finish_publication(publication_id, 'published', remote_id=result['media_id'])
        return {'status': 'published', 'platform': 'instagram', 'media_id': result['media_id']}
    except Exception as exc:
        finish_publication(publication_id, 'failed', error=str(exc)[:500])
        raise HTTPException(status_code=502, detail='Instagram publishing failed: ' + str(exc)[:300])

@app.post('/api/publish/youtube/drafts/{draft_id}')
async def publish_approved_youtube_draft(draft_id: int, request: PublishConfirmation):
    try:
        return await publish_one_youtube_draft(draft_id, confirm=request.confirm)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail='YouTube draft publishing failed: ' + str(exc)[:300])

@app.post('/api/publish/youtube/video')
async def publish_youtube_video_endpoint(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: str = Form(''),
    privacy_status: str = Form('unlisted'),
    confirm: bool = Form(False)
):
    if not confirm:
        raise HTTPException(status_code=400, detail='Confirm that you want to upload this video to YouTube.')
    suffix = Path(file.filename or '').suffix.lower()
    if suffix not in {'.mp4', '.mov', '.m4v', '.webm', '.avi', '.mkv'}:
        raise HTTPException(status_code=400, detail='Select a supported video file (MP4, MOV, M4V, WEBM, AVI, or MKV).')
    if not title.strip():
        raise HTTPException(status_code=400, detail='Video title is required.')
    path = UPLOAD_DIR / ('youtube_' + uuid4().hex + suffix)
    total = 0
    try:
        with path.open('wb') as output:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > 512 * 1024 * 1024:
                    raise HTTPException(status_code=413, detail='Maximum upload size is 512 MB.')
                output.write(chunk)
        result = await asyncio.to_thread(upload_youtube_video, path, title.strip(), description, privacy_status)
        return {'status': 'uploaded', **result}
    except HTTPException:
        raise
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail='YouTube upload failed: ' + str(exc)[:300])
    finally:
        await file.close()
        path.unlink(missing_ok=True)

@app.get('/api/youtube/live/status')
async def youtube_live_status():
    try:
        return await asyncio.to_thread(live_session_status)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail='Could not check YouTube Live status: ' + str(exc)[:250])

@app.post('/api/youtube/live/prepare')
async def youtube_live_prepare(request: LiveSessionRequest):
    if not request.confirm:
        raise HTTPException(status_code=400, detail='Confirm that you want to create a YouTube Live broadcast.')
    try:
        return await asyncio.to_thread(
            prepare_live_session, request.title, request.description, request.privacy_status
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail='Could not prepare YouTube Live: ' + str(exc)[:250])

@app.post('/api/youtube/live/go-live')
async def youtube_go_live(request: PublishConfirmation):
    if not request.confirm:
        raise HTTPException(status_code=400, detail='Confirm that the connected YouTube Live broadcast should go live.')
    try:
        return await asyncio.to_thread(go_live)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail='Could not switch YouTube broadcast live: ' + str(exc)[:250])

@app.post('/api/youtube/live/end')
async def youtube_end_live(request: PublishConfirmation):
    if not request.confirm:
        raise HTTPException(status_code=400, detail='Confirm that you want to end the YouTube Live broadcast.')
    try:
        return await asyncio.to_thread(end_live)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail='Could not end YouTube Live: ' + str(exc)[:250])
