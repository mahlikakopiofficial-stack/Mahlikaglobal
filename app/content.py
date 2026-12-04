DISCLAIMER = 'For general information only; not financial advice. Prices and data may be delayed. Verify with the original source.'

def market_caption(snapshot):
    lines = ['MAHLIKA MARKET UPDATE', '']
    for item in snapshot.get('crypto', [])[:5]:
        price, change = item.get('usd'), item.get('change_24h_pct')
        if price is not None:
            delta = ' | 24h: {:+.2f}%'.format(change) if isinstance(change, (int, float)) else ''
            lines.append('{}: USD {:,.2f}{}'.format(item['asset'].upper(), price, delta))
    fx = snapshot.get('fx', {})
    if fx.get('date'):
        lines += ['', 'USD reference rates ({}):'.format(fx['date'])]
        for currency, rate in list(fx.get('rates', {}).items())[:5]:
            lines.append('1 USD = {} {}'.format(rate, currency))
    lines += ['', DISCLAIMER, '#MAHLIKA #Markets #Crypto #Forex']
    return '\n'.join(lines)

def news_caption(item):
    return '\n'.join(['MAHLIKA NEWS BRIEF', item.get('title', ''),
                       'Source: ' + item.get('source', 'Original publisher'), item.get('url', ''), '',
                       DISCLAIMER, '#MAHLIKA #FinancialNews'])

def market_narration(snapshot):
    lines = ["Malika market update."]
    for item in snapshot.get("crypto", [])[:5]:
        price = item.get("usd")
        if price is None:
            continue
        label = str(item.get("asset", "crypto asset")).replace("-", " ").title()
        line = "{} is at {:,.2f} US dollars".format(label, price)
        change = item.get("change_24h_pct")
        if isinstance(change, (int, float)):
            line += ", with a twenty-four hour change of {:.2f} percent".format(change)
        lines.append(line + ".")
    fx = snapshot.get("fx", {})
    if fx.get("date") and fx.get("rates"):
        lines.append("Daily United States dollar reference rates, dated {}.".format(fx["date"]))
        for currency, rate in list(fx.get("rates", {}).items())[:4]:
            lines.append("One US dollar equals {} {}.".format(rate, currency))
    lines.append("Crypto data may be delayed. Foreign exchange values are daily reference rates, not live broker quotes. General information only, not financial advice.")
    return " ".join(lines)

def news_narration(item):
    title = (item.get("title") or "A financial news update").strip()
    source = (item.get("source") or "the original publisher").strip()
    return "Malika financial news brief. {}. Reported by {}. Read the original report using the source link in the post caption. General information only, not financial advice.".format(title, source)
