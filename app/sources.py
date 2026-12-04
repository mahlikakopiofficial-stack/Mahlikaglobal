import asyncio
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import feedparser
import httpx
from .config import settings

COINS = ['bitcoin', 'ethereum', 'solana', 'ripple', 'binancecoin']
CURRENCIES = ['USD', 'EUR', 'GBP', 'JPY']
NEWS_FEEDS = [
    ('Reuters via Google News', 'https://news.google.com/rss/search?q=when:24h+site:reuters.com/business&ceid=US:en&hl=en-US&gl=US'),
    ('CoinDesk', 'https://www.coindesk.com/arc/outboundfeeds/rss/'),
    ('Cointelegraph', 'https://cointelegraph.com/rss'),
    ('BBC Business', 'https://feeds.bbci.co.uk/news/business/rss.xml'),
]

_MARKET_CACHE = None
_MARKET_CACHE_AT = 0.0
_MARKET_LOCK = asyncio.Lock()
_NEWS_CACHE = None
_NEWS_CACHE_AT = 0.0
_NEWS_LOCK = asyncio.Lock()

async def crypto_prices():
    url = settings.coingecko_base_url + '/simple/price'
    params = {'ids': ','.join(COINS), 'vs_currencies': 'usd', 'include_24hr_change': 'true'}
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(url, params=params, headers={'accept': 'application/json'})
        response.raise_for_status()
        raw = response.json()
    return [{'asset': k, 'usd': v.get('usd'), 'change_24h_pct': v.get('usd_24h_change')} for k, v in raw.items()]

async def fx_reference_rates():
    url = settings.frankfurter_base_url + '/latest'
    params = {'from': 'USD', 'to': ','.join(c for c in CURRENCIES if c != 'USD')}
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()
    return {'base': data.get('base', 'USD'), 'date': data.get('date'), 'rates': data.get('rates', {}),
            'note': 'Daily reference rates; not live broker quotes or executable trading prices.'}

async def _fetch_major_news():
    items, seen = [], set()
    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
        for source, feed_url in NEWS_FEEDS:
            try:
                response = await client.get(feed_url, headers={'User-Agent': 'MAHLIKA-Global/1.0'})
                response.raise_for_status()
                feed = feedparser.parse(response.text)
                for entry in feed.entries:
                    title = (entry.get('title') or '').strip()
                    link = entry.get('link', '')
                    key = link or title.lower()
                    if not title or key in seen:
                        continue
                    seen.add(key)
                    published = entry.get('published', '')
                    try:
                        published = parsedate_to_datetime(published).astimezone(timezone.utc).isoformat()
                    except Exception:
                        published = entry.get('published', '')
                    items.append({'title': title, 'source': source, 'url': link, 'published': published,
                                  'summary': (entry.get('summary') or '')[:500]})
            except Exception as exc:
                items.append({'title': 'Feed temporarily unavailable: ' + source, 'source': source,
                              'url': '', 'published': '', 'summary': str(exc)[:180], 'error': True})
    items.sort(key=lambda x: x.get('published', ''), reverse=True)
    return items

async def major_news(limit=None, force=False):
    global _NEWS_CACHE, _NEWS_CACHE_AT
    limit = limit or settings.news_max_items
    ttl = max(30, settings.news_cache_seconds)
    now = time.monotonic()
    if not force and _NEWS_CACHE is not None and now - _NEWS_CACHE_AT < ttl:
        return _NEWS_CACHE[:limit]
    async with _NEWS_LOCK:
        now = time.monotonic()
        if not force and _NEWS_CACHE is not None and now - _NEWS_CACHE_AT < ttl:
            return _NEWS_CACHE[:limit]
        items = await _fetch_major_news()
        _NEWS_CACHE = items
        _NEWS_CACHE_AT = time.monotonic()
        return items[:limit]

async def market_snapshot(force=False):
    global _MARKET_CACHE, _MARKET_CACHE_AT
    ttl = max(30, settings.refresh_interval_seconds)
    now = time.monotonic()
    if not force and _MARKET_CACHE is not None and now - _MARKET_CACHE_AT < ttl:
        return _MARKET_CACHE
    async with _MARKET_LOCK:
        now = time.monotonic()
        if not force and _MARKET_CACHE is not None and now - _MARKET_CACHE_AT < ttl:
            return _MARKET_CACHE
        results = await asyncio.gather(crypto_prices(), fx_reference_rates(), return_exceptions=True)
        snapshot = {
            'crypto': results[0] if not isinstance(results[0], Exception) else [],
            'fx': results[1] if not isinstance(results[1], Exception) else {},
            'errors': [str(x) for x in results if isinstance(x, Exception)],
            'updated_at': datetime.now(timezone.utc).isoformat()
        }
        _MARKET_CACHE = snapshot
        _MARKET_CACHE_AT = time.monotonic()
        return snapshot
