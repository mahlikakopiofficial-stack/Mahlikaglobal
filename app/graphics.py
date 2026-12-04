from datetime import datetime, timezone
from pathlib import Path
import textwrap
from PIL import Image, ImageDraw, ImageFont

BG = "#0B1020"
PANEL = "#141C30"
LINE = "#26334D"
GOLD = "#D6B56D"
WHITE = "#EDF2FB"
MUTED = "#9AABC5"
GREEN = "#69C69A"
RED = "#E17C7C"
MEDIA_DIR = Path("media")

def _font(size, bold=False):
    names = ["DejaVuSans-Bold.ttf", "arialbd.ttf"] if bold else ["DejaVuSans.ttf", "arial.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size=size)
        except OSError:
            continue
    return ImageFont.load_default()

def _new_canvas(kicker):
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (1080, 1350), BG)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((44, 44, 1036, 1306), radius=34, fill=PANEL, outline=LINE, width=3)
    draw.text((92, 86), "MAHLIKA", font=_font(54, True), fill=GOLD)
    draw.text((94, 152), "GLOBAL FINANCIAL DESK", font=_font(22, True), fill=MUTED)
    draw.text((990, 111), kicker.upper(), font=_font(19, True), fill=GOLD, anchor="ra")
    draw.line((92, 210, 988, 210), fill=LINE, width=3)
    return image, draw

def _save(image, prefix):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    path = MEDIA_DIR / f"{prefix}_{stamp}.png"
    image.save(path, format="PNG", optimize=True)
    return path

def _wrap(draw, text, font, max_width):
    words = (text or "").split()
    lines, current = [], ""
    for word in words:
        candidate = word if not current else current + " " + word
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

def create_market_card(snapshot):
    image, draw = _new_canvas("Market snapshot")
    draw.text((92, 252), "CRYPTO MARKET SNAPSHOT", font=_font(30, True), fill=WHITE)
    draw.text((92, 300), "USD PRICES  |  24-HOUR CHANGE", font=_font(18, True), fill=MUTED)
    y = 366
    crypto = snapshot.get("crypto", [])[:6]
    if not crypto:
        draw.text((92, y), "Market data is currently unavailable.", font=_font(25), fill=MUTED)
    for item in crypto:
        name = str(item.get("asset", "ASSET")).upper()[:18]
        price = item.get("usd")
        change = item.get("change_24h_pct")
        draw.rounded_rectangle((84, y - 16, 996, y + 83), radius=16, fill=BG)
        draw.text((112, y + 5), name, font=_font(25, True), fill=WHITE)
        price_text = "USD " + format(price, ",.2f") if isinstance(price, (int, float)) else "Unavailable"
        draw.text((966, y + 4), price_text, font=_font(24, True), fill=GOLD, anchor="ra")
        if isinstance(change, (int, float)):
            delta = ("+" if change > 0 else "") + format(change, ".2f") + "%  /  24H"
            draw.text((112, y + 45), delta, font=_font(17), fill=GREEN if change >= 0 else RED)
            center = 700
            draw.line((590, y + 73, 810, y + 73), fill=LINE, width=4)
            width = min(abs(change) * 9, 100)
            left = center if change >= 0 else center - width
            right = center + width if change >= 0 else center
            draw.rounded_rectangle((left, y + 66, right, y + 80), radius=6,
                                   fill=GREEN if change >= 0 else RED)
        y += 114
    fx = snapshot.get("fx", {})
    rates = list(fx.get("rates", {}).items())[:5]
    if rates:
        draw.text((92, y + 4), "FOREX REFERENCE RATES", font=_font(23, True), fill=WHITE)
        draw.text((92, y + 42), "1 USD BASE  |  " + str(fx.get("date", "date unavailable")), font=_font(16), fill=MUTED)
        y += 82
        text = "     ".join(f"{currency} {rate}" for currency, rate in rates)
        draw.text((92, y), text[:85], font=_font(18), fill=GOLD)
    draw.line((92, 1170, 988, 1170), fill=LINE, width=2)
    draw.text((92, 1195), "Reference information only. Not financial advice.", font=_font(17), fill=MUTED)
    draw.text((92, 1230), "Crypto data may be delayed. FX figures are daily reference rates,", font=_font(15), fill=MUTED)
    draw.text((92, 1257), "not live broker quotes. Verify data before sharing.", font=_font(15), fill=MUTED)
    return _save(image, "market")

def create_news_card(item):
    image, draw = _new_canvas("News brief")
    draw.text((92, 260), "MAJOR FINANCIAL NEWS", font=_font(28, True), fill=GOLD)
    title = str(item.get("title", "Headline unavailable")).strip()
    font = _font(42, True)
    lines = _wrap(draw, title, font, 850)[:6]
    y = 345
    for line in lines:
        draw.text((92, y), line, font=font, fill=WHITE)
        y += 58
    y += 30
    draw.line((92, y, 988, y), fill=LINE, width=3)
    y += 36
    draw.text((92, y), "PUBLISHER", font=_font(17, True), fill=MUTED)
    draw.text((92, y + 31), str(item.get("source", "Original publisher"))[:64], font=_font(26, True), fill=GOLD)
    y += 102
    draw.text((92, y), "PUBLISHED", font=_font(17, True), fill=MUTED)
    draw.text((92, y + 31), str(item.get("published") or "Date not supplied")[:64], font=_font(20), fill=WHITE)
    y += 100
    topics = ", ".join(item.get("topics", [])) or "Financial news"
    draw.text((92, y), "TOPICS  " + topics[:90], font=_font(18), fill=MUTED)
    draw.line((92, 1170, 988, 1170), fill=LINE, width=2)
    draw.text((92, 1195), "Source attribution belongs with the post caption.", font=_font(17), fill=MUTED)
    draw.text((92, 1230), "For general information only. Not financial advice.", font=_font(17), fill=MUTED)
    draw.text((92, 1257), "Read and verify the original report before sharing.", font=_font(15), fill=MUTED)
    return _save(image, "news")
