from app.news_intelligence import score_news_item

def test_major_macro_headline_is_classified():
    item = score_news_item({"title": "Federal Reserve signals possible interest rate cut", "summary": ""})
    assert item["is_major"] is True
    assert "central_banks" in item["topics"]

def test_unrelated_headline_is_not_major():
    item = score_news_item({"title": "Local sports team announces new coach", "summary": ""})
    assert item["is_major"] is False
