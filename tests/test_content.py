from app.content import market_caption, news_caption, DISCLAIMER

def test_market_caption_contains_disclaimer():
    text = market_caption({'crypto':[{'asset':'bitcoin','usd':100,'change_24h_pct':1.2}], 'fx':{}})
    assert 'BITCOIN' in text
    assert DISCLAIMER in text

def test_news_caption_has_source():
    text = news_caption({'title':'Example headline','source':'Example News','url':'https://example.com'})
    assert 'Example News' in text
    assert 'Example headline' in text
