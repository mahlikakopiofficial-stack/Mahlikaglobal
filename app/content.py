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
