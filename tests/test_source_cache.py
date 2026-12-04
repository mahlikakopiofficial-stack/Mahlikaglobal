import asyncio
from app import sources

def test_market_snapshot_uses_cache_until_forced(monkeypatch):
    calls = {"crypto": 0, "fx": 0}
    monkeypatch.setattr(sources.settings, "refresh_interval_seconds", 300)
    sources._MARKET_CACHE = None
    sources._MARKET_CACHE_AT = 0.0

    async def fake_crypto():
        calls["crypto"] += 1
        return [{"asset": "bitcoin", "usd": 123.0}]
    async def fake_fx():
        calls["fx"] += 1
        return {"date": "2026-12-04", "rates": {"EUR": 0.9}}

    monkeypatch.setattr(sources, "crypto_prices", fake_crypto)
    monkeypatch.setattr(sources, "fx_reference_rates", fake_fx)

    async def scenario():
        first = await sources.market_snapshot()
        second = await sources.market_snapshot()
        assert first == second
        assert calls == {"crypto": 1, "fx": 1}
        await sources.market_snapshot(force=True)
        assert calls == {"crypto": 2, "fx": 2}

    asyncio.run(scenario())

def test_news_feed_cache_respects_limit_and_force(monkeypatch):
    calls = {"fetch": 0}
    monkeypatch.setattr(sources.settings, "news_cache_seconds", 300)
    sources._NEWS_CACHE = None
    sources._NEWS_CACHE_AT = 0.0

    async def fake_fetch():
        calls["fetch"] += 1
        return [{"title": "First"}, {"title": "Second"}]

    monkeypatch.setattr(sources, "_fetch_major_news", fake_fetch)

    async def scenario():
        one = await sources.major_news(limit=1)
        two = await sources.major_news(limit=2)
        assert len(one) == 1
        assert len(two) == 2
        assert calls["fetch"] == 1
        await sources.major_news(force=True)
        assert calls["fetch"] == 2

    asyncio.run(scenario())
