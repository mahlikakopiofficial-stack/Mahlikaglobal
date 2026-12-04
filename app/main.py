from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from .config import settings
from .sources import market_snapshot, major_news
from .content import market_caption, news_caption
from .publishing import connection_status
from .storage import (init_db, create_draft, list_drafts, review_draft,
                      ingest_news_items, list_major_news, get_news_item,
                      create_news_draft_once)
from .scheduler import scheduled_news_cycle
from .graphics import create_market_card, create_news_card

scheduler = AsyncIOScheduler(timezone='UTC')
MEDIA_DIR = Path('media')
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    if settings.scheduled_news_enabled:
        scheduler.add_job(scheduled_news_cycle, 'interval',
                          minutes=settings.news_refresh_minutes,
                          id='news_collection_and_draft_queue',
                          max_instances=1, coalesce=True,
                          next_run_time=datetime.now(timezone.utc))
        scheduler.start()
    yield
    if scheduler.running:
        scheduler.shutdown(wait=False)

app = FastAPI(title=settings.app_name, version="0.3.0", lifespan=lifespan)
app.mount('/static', StaticFiles(directory='app/static'), name='static')
app.mount('/media', StaticFiles(directory=str(MEDIA_DIR)), name='media')

class ReviewRequest(BaseModel):
    approve: bool

@app.get('/', response_class=HTMLResponse)
async def home():
    with open('app/static/index.html', encoding='utf-8') as f:
        return f.read()

@app.get('/api/health')
async def health():
    return {'status': 'ok', 'app': settings.app_name, 'version': '0.3.0'}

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

@app.get('/api/automation')
async def automation():
    return {'scheduled_news_enabled': settings.scheduled_news_enabled,
            'news_refresh_minutes': settings.news_refresh_minutes,
            'max_news_drafts_per_cycle': settings.max_news_drafts_per_cycle,
            'scheduler_running': scheduler.running,
            'publishing_enabled': False,
            'note': 'Automation collects news and creates drafts for review. It does not publish posts.'}

@app.get('/api/draft')
async def draft():
    snapshot = await market_snapshot()
    return {'caption': market_caption(snapshot), 'status': 'draft_only'}

@app.post('/api/drafts')
async def save_market_draft():
    caption = market_caption(await market_snapshot())
    draft_id = create_draft(caption, kind='market')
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
async def generate_market_card():
    path = create_market_card(await market_snapshot())
    return {'url': '/media/' + path.name, 'filename': path.name, 'format': '1080x1350 PNG'}

@app.post('/api/cards/news/item/{news_id}')
async def generate_news_card(news_id: int):
    item = get_news_item(news_id)
    if not item or not item.get('is_major'):
        raise HTTPException(status_code=404, detail='Major news item not found')
    path = create_news_card(item)
    return {'url': '/media/' + path.name, 'filename': path.name, 'format': '1080x1350 PNG'}
