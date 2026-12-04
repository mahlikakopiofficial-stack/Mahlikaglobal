from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from .config import settings
from .sources import market_snapshot, major_news
from .content import market_caption, news_caption
from .publishing import connection_status
from .storage import init_db, create_draft, list_drafts, review_draft

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title=settings.app_name, version="0.2.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

class ReviewRequest(BaseModel):
    approve: bool

@app.get("/", response_class=HTMLResponse)
async def home():
    with open("app/static/index.html", encoding="utf-8") as f:
        return f.read()

@app.get("/api/health")
async def health():
    return {"status": "ok", "app": settings.app_name, "version": "0.2.0"}

@app.get("/api/market")
async def market():
    return await market_snapshot()

@app.get("/api/news")
async def news():
    return {"items": await major_news()}

@app.get("/api/publishing")
async def publishing():
    return connection_status()

@app.get("/api/draft")
async def draft():
    snapshot = await market_snapshot()
    return {"caption": market_caption(snapshot), "status": "draft_only"}

@app.post("/api/drafts")
async def save_market_draft():
    snapshot = await market_snapshot()
    caption = market_caption(snapshot)
    draft_id = create_draft(caption, kind="market")
    return {"id": draft_id, "status": "pending_review", "caption": caption}

@app.post("/api/drafts/news/{news_index}")
async def save_news_draft(news_index: int):
    items = await major_news()
    if news_index < 0 or news_index >= len(items):
        raise HTTPException(status_code=404, detail="News item not found")
    caption = news_caption(items[news_index])
    draft_id = create_draft(caption, kind="news")
    return {"id": draft_id, "status": "pending_review", "caption": caption}

@app.get("/api/drafts")
async def drafts():
    return {"items": list_drafts()}

@app.post("/api/drafts/{draft_id}/review")
async def review(draft_id: int, request: ReviewRequest):
    if not review_draft(draft_id, request.approve):
        raise HTTPException(status_code=404, detail="Pending draft not found")
    return {"id": draft_id, "status": "approved" if request.approve else "rejected"}
