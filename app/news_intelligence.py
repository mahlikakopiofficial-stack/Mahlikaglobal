import re

TOPIC_RULES = {
    "central_banks": (3, ["federal reserve", "interest rate", "rate cut", "rate hike", "central bank", "monetary policy", "ecb", "bank of england", "bank of japan", "boj"]),
    "macro_economy": (2, ["inflation", "consumer price index", "cpi", "producer prices", "gdp", "gross domestic product", "jobs report", "unemployment", "payrolls", "recession", "pmi", "trade deficit", "tariff"]),
    "financial_markets": (2, ["stock market", "s&p 500", "nasdaq", "dow jones", "bond yield", "treasury yield", "forex", "currency market", "us dollar", "oil price", "gold price", "market selloff", "market rally"]),
    "crypto_markets": (2, ["bitcoin", "ethereum", "crypto", "cryptocurrency", "stablecoin", "blockchain", "spot etf", "digital asset"]),
    "regulation_policy": (2, ["securities and exchange commission", "sec ", "regulator", "regulation", "lawsuit", "enforcement action", "approved etf", "sanctions"]),
    "companies": (1, ["quarterly earnings", "revenue forecast", "initial public offering", "ipo", "merger", "acquisition", "bankruptcy"])
}

def _matches(text, phrase):
    phrase = phrase.strip()
    if not phrase:
        return False
    if len(phrase) <= 4 and phrase.isalpha():
        return re.search(r"\\b" + re.escape(phrase) + r"\\b", text) is not None
    return phrase in text

def score_news_item(item):
    title = (item.get("title") or "").strip()
    summary = (item.get("summary") or "").strip()
    text = (title + " " + summary).lower()
    score, topics = 0, []
    for topic, (weight, terms) in TOPIC_RULES.items():
        if any(_matches(text, term) for term in terms):
            score += weight
            topics.append(topic)
    score = min(score, 10)
    return {
        **item,
        "importance_score": score,
        "topics": topics,
        "is_major": score >= 2,
        "importance_label": "Major" if score >= 2 else "Routine"
    }
