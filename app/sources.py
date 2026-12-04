import asyncio
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import feedparser
import httpx
from .config import settings

COINS = ['bitcoin', 'ethereum', 'solana', 'ripple', 'binancecoin']
CURRENCIES = ['USD', 'EUR', 'GBP', 'JPY', 'KWD', 'PHP']
NEWS_FEEDS = [
    ('Reuters Business', 'https://feeds.reuters.com/reuters/businessNews'),
    ('CoinDesk', 'https://www.coindesk.com/arc/outboundfeeds/rss/'),
    ('Cointelegraph', 'https://cointelegraph.com/rss'),
    ('BBC Business', 'https://feeds.bbci.co.uk/news/business/rss.xml'),
]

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

async def major_news(limit=None):
    limit = limit or settings.news_max_items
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
                        pass
                    items.append({'title': title, 'source': source, 'url': link, 'published': published,
                                  'summary': (entry.get('summary') or '')[:500]})
            except Exception as exc:
                items.append({'title': 'Feed temporarily unavailable: ' + source, 'source': source,
                              'url': '', 'published': '', 'summary': str(exc)[:180], 'error': True})
    items.sort(key=lambda x: x.get('published', ''), reverse=True)
    return items[:limit]

async def market_snapshot():
    results = await asyncio.gather(crypto_prices(), fx_reference_rates(), return_exceptions=True)
    return {'crypto': results[0] if not isinstance(results[0], Exception) else [],
            'fx': results[1] if not isinstance(results[1], Exception) else {},
            'errors': [str(x) for x in results if isinstance(x, Exception)],
            'updated_at': datetime.now(timezone.utc).isoformat()}
