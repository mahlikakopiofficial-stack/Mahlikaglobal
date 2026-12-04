from app.content import market_caption, news_caption, DISCLAIMER, market_narration, news_narration

def test_market_caption_contains_disclaimer():
    text = market_caption({'crypto':[{'asset':'bitcoin','usd':100,'change_24h_pct':1.2}], 'fx':{}})
    assert 'BITCOIN' in text
    assert DISCLAIMER in text

def test_news_caption_has_source():
    text = news_caption({'title':'Example headline','source':'Example News','url':'https://example.com'})
    assert 'Example News' in text
    assert 'Example headline' in text

def test_market_narration_is_plain_market_information():
    text = market_narration({
        "crypto": [{"asset": "bitcoin", "usd": 100000, "change_24h_pct": 1.5}],
        "fx": {"date": "2026-12-04", "rates": {"EUR": 0.9}}
    })
    assert "Malika market update" in text
    assert "Bitcoin is at 100,000.00 US dollars" in text
    assert "not financial advice" in text
    assert "not live broker quotes" in text

def test_news_narration_keeps_publisher_attribution():
    text = news_narration({"title": "Central bank announces policy decision", "source": "Example News"})
    assert "Central bank announces policy decision" in text
    assert "Example News" in text
