"""Загружает фото товаров из постов публичного Telegram-канала.

    python manage.py import_tg_photos              # товарам без фото
    python manage.py import_tg_photos --force      # перезаписать фото у всех товаров с номером поста
    python manage.py import_tg_photos --post 1713  # только один пост
    python manage.py import_tg_photos --max 6      # не больше 6 фото на товар

Берёт номер поста из поля «номер поста в канале» (tg_post_id), открывает
веб-версию канала t.me/s/<канал>, собирает фото альбома этого поста и
сохраняет их в товар. Видео пропускаются. Фото уменьшаются до 1600 px.
"""
import io
import re
import time
import urllib.request
from html import unescape

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from PIL import Image, ImageOps

from apps.shop.models import Product, ProductImage

UA = {"User-Agent": "Mozilla/5.0 (compatible; IBUY-site importer)"}
MAX_SIDE = 1600


def fetch(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "replace")


def parse_page(html, channel):
    """Возвращает ({post_id: [url фото, ...]}, все номера постов на странице)."""
    photos_by_post, ids = {}, set()
    for chunk in re.split(r'<div class="tgme_widget_message_wrap', html)[1:]:
        m = re.search(rf'data-post="{re.escape(channel)}/(\d+)"', chunk)
        if not m:
            continue
        pid = int(m.group(1))
        ids.add(pid)
        photos = re.findall(
            r'<a class="tgme_widget_message_photo_wrap[^"]*"[^>]*?background-image:url\(\'([^\']+)\'\)', chunk
        )
        if photos:
            photos_by_post[pid] = [unescape(u) for u in photos]
    return photos_by_post, ids


def to_jpeg(data):
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, "JPEG", quality=85, optimize=True, progressive=True)
    return out.getvalue()


class Command(BaseCommand):
    help = "Загружает фото товаров из постов Telegram-канала"

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="заменить уже загруженные фото")
        parser.add_argument("--post", type=int, help="только товар с этим номером поста")
        parser.add_argument("--max", type=int, default=10, help="максимум фото на товар (по умолчанию 10)")
        parser.add_argument("--channel", default=settings.IBUY["TG_CHANNEL"])

    def handle(self, *args, force=False, post=None, max=10, channel="", **opts):
        qs = Product.objects.filter(tg_post_id__isnull=False)
        if post:
            qs = qs.filter(tg_post_id=post)
        if not force:
            qs = qs.filter(images__isnull=True)
        products = {p.tg_post_id: p for p in qs}
        if not products:
            self.stdout.write("Нечего загружать: у всех товаров уже есть фото (или нет номера поста).")
            return

        photos = self.collect(channel, set(products))
        done = missing = 0
        for pid, product in sorted(products.items(), reverse=True):
            urls = photos.get(pid, [])[:max]
            if not urls:
                missing += 1
                self.stdout.write(self.style.WARNING(f"  пост {pid}: фото не найдены — {product}"))
                continue
            if force:
                for img in product.images.all():
                    img.image.delete(save=False)
                    img.delete()
            saved = 0
            for i, url in enumerate(urls):
                try:
                    data = to_jpeg(fetch(url, binary=True))
                except Exception as e:  # битая ссылка не должна останавливать импорт
                    self.stdout.write(self.style.WARNING(f"  пост {pid}, фото {i + 1}: {e}"))
                    continue
                ProductImage.objects.create(
                    product=product, sort_order=i,
                    alt=f"{product.full_title}, фото {i + 1}",
                    image=ContentFile(data, name=f"tg-{pid}-{i + 1}.jpg"),
                )
                saved += 1
            done += 1
            self.stdout.write(f"  пост {pid}: {saved} фото — {product}")

        self.stdout.write(self.style.SUCCESS(f"Готово: фото добавлены к {done} товарам, не найдено: {missing}."))

    def collect(self, channel, wanted):
        """Листает веб-версию канала назад (по ~20 постов), пока не найдёт все нужные посты."""
        found, before, lowest = {}, max(wanted) + 1, min(wanted)
        for _ in range(500):
            try:
                photos, ids = parse_page(fetch(f"https://t.me/s/{channel}?before={before}"), channel)
            except Exception as e:
                raise CommandError(f"Не удалось открыть t.me/s/{channel}: {e}")
            found.update({k: v for k, v in photos.items() if k in wanted})
            if not ids or wanted <= set(found) or min(ids) <= lowest or min(ids) >= before:
                break
            before = min(ids)
            time.sleep(0.5)
        return found
