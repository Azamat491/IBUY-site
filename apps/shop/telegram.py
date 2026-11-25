"""Чтение публичного Telegram-канала (веб-версия t.me/s/<канал>).

Используется командой import_tg_photos и кнопкой «Добавить из Telegram» в админке.
"""
import io
import re
import time
import urllib.request
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from html import unescape

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

UA = {"User-Agent": "Mozilla/5.0 (compatible; IBUY-site importer)"}
MAX_SIDE = 1600


def fetch(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "replace")


def _clean(html):
    html = re.sub(r"<br\s*/?>", "\n", html)
    return unescape(re.sub(r"<[^>]+>", "", html)).strip()


@dataclass
class Post:
    id: int
    text: str = ""
    photos: list = field(default_factory=list)


def parse_page(html, channel):
    """Возвращает ({post_id: [url фото, ...]}, все номера постов на странице)."""
    posts = parse_posts(html, channel)
    return {p.id: p.photos for p in posts.values() if p.photos}, set(posts)


def parse_posts(html, channel):
    """{post_id: Post} для всех постов на странице t.me/s/…"""
    result = {}
    for chunk in re.split(r'<div class="tgme_widget_message_wrap', html)[1:]:
        m = re.search(rf'data-post="{re.escape(channel)}/(\d+)"', chunk)
        if not m:
            continue
        pid = int(m.group(1))
        photos = re.findall(
            r'<a class="tgme_widget_message_photo_wrap[^"]*"[^>]*?background-image:url\(\'([^\']+)\'\)', chunk
        )
        text = re.search(r'tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', chunk, re.S)
        result[pid] = Post(pid, _clean(text.group(1)) if text else "", [unescape(u) for u in photos])
    return result


def collect(channel, wanted, max_pages=500):
    """Листает канал назад, пока не найдёт все нужные посты. {post_id: Post}"""
    found, before, lowest = {}, max(wanted) + 1, min(wanted)
    for _ in range(max_pages):
        posts = parse_posts(fetch(f"https://t.me/s/{channel}?before={before}"), channel)
        found.update({k: v for k, v in posts.items() if k in wanted})
        if not posts or wanted <= set(found) or min(posts) <= lowest or min(posts) >= before:
            break
        before = min(posts)
        time.sleep(0.5)
    return found


def to_jpeg(data):
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, "JPEG", quality=85, optimize=True, progressive=True)
    return out.getvalue()


def save_photos(product, urls, replace=False):
    """Скачивает фото и прикрепляет к товару. Возвращает число сохранённых."""
    from .models import ProductImage

    if replace:
        for img in product.images.all():
            img.image.delete(save=False)
            img.delete()
    saved = 0
    for i, url in enumerate(urls):
        try:
            data = to_jpeg(fetch(url, binary=True))
        except Exception:
            continue
        ProductImage.objects.create(
            product=product, sort_order=i, alt=f"{product.full_title}, фото {i + 1}",
            image=ContentFile(data, name=f"tg-{product.tg_post_id or product.pk}-{i + 1}.jpg"),
        )
        saved += 1
    return saved


# --- Разбор текста поста --------------------------------------------------
# Формат канала:
#   Saint Laurent Sneakers
#   • Размер: 44 (29 см)
#   • Состояние: 9.5/10, полный комплект с пыльником
#   • Цена: 24.990 ₽            (или «16.990 ₽ -> 10.990 ₽» для скидки)

CATEGORY_WORDS = [
    ("Лонгсливы", r"long ?sleeve|лонгслив"),
    ("Худи", r"hoodie|худи|zip"),
    ("Футболки", r"t-?shirt|tee\b|футболк"),
    ("Куртки", r"jacket|bomber|coat|куртк|бомбер|пальто"),
    ("Брюки и джинсы", r"jeans|pants|trousers|джинс|брюк"),
    ("Обувь", r"sneaker|shoes|boots|loafer|кроссов|обув|кед"),
    ("Сумки", r"\bbag\b|clutch|tote|сумк|клатч"),
    ("Головные уборы", r"\bcap\b|\bhat\b|beanie|кепк|шапк"),
]

SKETCH_WORDS = [
    ("wallet", r"wallet|cardholder|кошел"),
    ("watch", r"watch|часы"),
    ("belt", r"belt|ремень"),
    ("glasses", r"sunglasses|glasses|очки"),
    ("bracelet", r"bracelet|ring|necklace|браслет|кольц|цеп"),
    ("zip", r"zip"),
]


def _num(s):
    return int(re.sub(r"\D", "", s)) if re.search(r"\d", s) else None


def parse_text(text):
    """Достаёт из текста поста поля товара. Неизвестное — пустое."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    title = lines[0] if lines else ""

    def field_(name):
        m = re.search(rf"{name}\s*:?\s*([^\n]+)", text, re.I)
        return m.group(1).strip() if m else ""

    size = field_("Размер")
    cond_raw = field_("Состояние")
    price_raw = field_("Цена")
    prices = [_num(p) for p in re.findall(r"\d[\d .,]*\d|\d", price_raw.split("/")[0])]
    prices = [p for p in prices if p and p >= 100]

    data = {"title": title, "size": size or "One Size", "price": prices[-1] if prices else None,
            "old_price": prices[0] if len(prices) > 1 and prices[0] > prices[-1] else None,
            "is_new": False, "condition": None, "condition_note": ""}

    m = re.match(r"(\d+(?:[.,]\d)?)\s*/\s*10\s*,?\s*(.*)", cond_raw)
    if m:
        try:
            data["condition"] = Decimal(m.group(1).replace(",", "."))
        except InvalidOperation:
            pass
        data["condition_note"] = m.group(2).strip()
    elif re.match(r"нов", cond_raw, re.I):
        data["is_new"] = True
        data["condition_note"] = re.sub(r"^нов\w*\s*,?\s*", "", cond_raw, flags=re.I)

    low = title.lower()
    data["category"] = next((name for name, rx in CATEGORY_WORDS if re.search(rx, low)), "Аксессуары")
    data["sketch"] = next((k for k, rx in SKETCH_WORDS if re.search(rx, low)), "")
    # «#подзаказ» в посте — вещь под заказ; откуда везём — по упоминанию страны.
    data["preorder"] = bool(re.search(r"#под\s?заказ", text, re.I))
    data["origin"] = "kr" if re.search(r"коре", text, re.I) else "cn" if re.search(r"кита", text, re.I) else ""
    extra = [ln.lstrip("-–• ").strip() for ln in lines[1:] if ln.startswith(("-", "–"))]
    data["description"] = "\n".join(extra)
    return data
