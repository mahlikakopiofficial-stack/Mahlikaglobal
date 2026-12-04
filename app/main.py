from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from .config import settings
from .sources import market_snapshot, major_news
from .content import market_caption
from .publishing import connection_status

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title=settings.app_name, version='0.1.0', lifespan=lifespan)
app.mount('/static', StaticFiles(directory='app/static'), name='static')

@app.get('/', response_class=HTMLResponse)
async def home():
    with open('app/static/index.html', encoding='utf-8') as f:
        return f.read()

@app.get('/api/health')
async def health():
    return {'status': 'ok', 'app': settings.app_name, 'version': '0.1.0'}

@app.get('/api/market')
async def market():
    return await market_snapshot()

@app.get('/api/news')
async def news():
    return {'items': await major_news()}

@app.get('/api/publishing')
async def publishing():
    return connection_status()

@app.get('/api/draft')
async def draft():
    return {'caption': market_caption(await market_snapshot()), 'status': 'draft_only'}
