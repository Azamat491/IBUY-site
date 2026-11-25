"""Загружает фото товаров из постов публичного Telegram-канала.

    python manage.py import_tg_photos              # товарам без фото
    python manage.py import_tg_photos --force      # перезаписать фото у всех товаров с номером поста
    python manage.py import_tg_photos --post 1713  # только один пост
    python manage.py import_tg_photos --max 6      # не больше 6 фото на товар

Берёт номер поста из поля «номер поста в канале» (tg_post_id), открывает
веб-версию канала t.me/s/<канал>, собирает фото альбома этого поста и
сохраняет их в товар. Видео пропускаются. Фото уменьшаются до 1600 px.
"""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.shop.models import Product
from apps.shop.telegram import collect, parse_page, save_photos  # noqa: F401  (parse_page — для тестов)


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
        try:
            posts = collect(channel, set(products))
        except Exception as e:
            raise CommandError(f"Не удалось открыть t.me/s/{channel}: {e}")

        done = missing = 0
        for pid, product in sorted(products.items(), reverse=True):
            urls = posts.get(pid).photos[:max] if pid in posts else []
            if not urls:
                missing += 1
                self.stdout.write(self.style.WARNING(f"  пост {pid}: фото не найдены — {product}"))
                continue
            saved = save_photos(product, urls, replace=force)
            done += 1
            self.stdout.write(f"  пост {pid}: {saved} фото — {product}")
        self.stdout.write(self.style.SUCCESS(f"Готово: фото добавлены к {done} товарам, не найдено: {missing}."))
