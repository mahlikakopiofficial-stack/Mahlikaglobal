from PIL import Image
from app.graphics import create_market_card, create_news_card

def test_market_card_is_instagram_portrait(tmp_path, monkeypatch):
    import app.graphics as graphics
    monkeypatch.setattr(graphics, "MEDIA_DIR", tmp_path)
    path = create_market_card({"crypto": [{"asset": "bitcoin", "usd": 50000, "change_24h_pct": 2.5}], "fx": {"date": "2026-12-04", "rates": {"EUR": 0.9}}})
    with Image.open(path) as image:
        assert image.size == (1080, 1350)
        assert image.format == "PNG"

def test_news_card_is_created(tmp_path, monkeypatch):
    import app.graphics as graphics
    monkeypatch.setattr(graphics, "MEDIA_DIR", tmp_path)
    path = create_news_card({"title": "Central bank announces interest rate decision", "source": "Example", "published": "2026-12-04", "topics": ["central_banks"]})
    assert path.exists()
