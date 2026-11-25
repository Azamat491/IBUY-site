"""Демо-наполнение: вещи из постов канала @IBUYrussia и FAQ.

    python manage.py seed_demo           # добавить (повторный запуск ничего не дублирует)
    python manage.py seed_demo --reset   # удалить товары/бренды/категории/FAQ и заполнить заново

Цены и наличие взяты из постов осенью 2026 и могли устареть —
перед запуском замените их актуальными через админку.
"""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.pages.models import FaqItem
from apps.shop.models import Brand, Category, Product, Variant

CATEGORIES = [
    ("Футболки", "tee"), ("Лонгсливы", "longsleeve"), ("Худи", "hoodie"), ("Куртки", "jacket"),
    ("Брюки и джинсы", "pants"), ("Обувь", "shoe"), ("Сумки", "bag"), ("Головные уборы", "cap"),
    ("Аксессуары", "bracelet"),
]

# (пост, бренд, название, категория, размер, состояние, цена, старая цена, примечание, эскиз)
ITEMS = [
    (1732, None, "Shark Tail Bracelet", "Аксессуары", "One Size", "new", 999, None, "два цвета: тёмно-синий и голубой", "bracelet"),
    (1727, "Louis Vuitton", "Light Jacket", "Куртки", "52", "9.5", 34990, None, "", ""),
    (1723, "Dolce & Gabbana", "Watch", "Аксессуары", "One Size", "9", 7990, None, "", "watch"),
    (1718, "Saint Laurent", "Sneakers", "Обувь", "44 (29 см)", "9.5", 24990, None, "полный комплект с пыльником", ""),
    (1713, "Loro Piana", "Open Walk Shoes", "Обувь", "43 (28,5 см)", "9", 31990, None, "", ""),
    (1708, "1017 ALYX 9SM", "Pants", "Брюки и джинсы", "M", "10", 9990, None, "", ""),
    (1701, "Louis Vuitton", "Belt", "Аксессуары", "115", "9", 14990, None, "в комплекте пыльник", "belt"),
    (1699, "Rhude", "Horses T-Shirt", "Футболки", "M (M-L)", "9", 11990, None, "", ""),
    (1697, "Saint Laurent", "Car Print T-Shirt", "Футболки", "L (M)", "9", 12990, None, "", ""),
    (1692, "Off-White", "Out Of Office «For Walking» Sneakers", "Обувь", "41", "9", 17990, None, "полный комплект", ""),
    (1689, "Burberry", "Hoodie", "Худи", "XL (M-L)", "9", 17990, None, "", ""),
    (1686, "C.P. Company", "Zip Hoodie", "Худи", "L", "10", 19990, None, "с навесными бирками", "zip"),
    (1682, "Balenciaga", "Runner Sneakers", "Обувь", "45 (30 см)", "9", 29990, None, "", ""),
    (1680, "Dolce & Gabbana", "Jeans", "Брюки и джинсы", "48 (M)", "9", 6990, None, "", ""),
    (1678, "Prada", "Jeans", "Брюки и джинсы", "33 (M)", "9", 6990, None, "", ""),
    (1674, "Zilli", "Jeans", "Брюки и джинсы", "48 (M)", "9", 6990, None, "", ""),
    (1670, "C.P. Company", "Jacket", "Куртки", "48 (M)", "9", 29990, None, "", ""),
    (1648, "Celine", "Sneakers", "Обувь", "42", "8", 10990, None, "", ""),
    (1645, "Dolce & Gabbana", "Sandpiper Brushed Silver", "Аксессуары", "One Size", "9", 7990, None, "", "watch"),
    (1642, "Yohji Yamamoto", "Shoulder Bag", "Сумки", "One Size", "9", 7990, None, "", ""),
    (1637, "Ziggy Chen", "SS2021 Shoulder Bag", "Сумки", "One Size", "10", 29990, None, "высота 35 см", ""),
    (1633, "Saint Laurent", "Teddy Bomber Jacket", "Куртки", "50 (L)", "9", 49990, None, "", ""),
    (1628, "Saint Laurent", "Teddy Wool Bomber Jacket", "Куртки", "50 (L)", "9", 59990, None, "", ""),
    (1597, "Christian Dior", "Aviator Sunglasses", "Аксессуары", "One Size", "new", 19990, None, "полный комплект", "glasses"),
    (1595, "Acne Studios", "Small Logo T-Shirt", "Футболки", "XL", "9", 7990, None, "", ""),
    (1592, "Valentino Garavani", "Open Sneakers", "Обувь", "41", "9", 15990, None, "", ""),
    (1589, "Saint Laurent", "Sneakers", "Обувь", "42", "9", 19990, None, "", ""),
    (1586, "Yohji Yamamoto", "Clutch Bag", "Сумки", "One Size", "new", 6990, None, "", ""),
    (1584, "Saint Laurent", "Mono Boob Dress Drawing T-Shirt", "Футболки", "M", "9", 15990, None, "", ""),
    (1582, "Chrome Hearts", "Logo USA Hoodie", "Худи", "M", "9", 64990, None, "", ""),
    (1578, "Chrome Hearts", "Leather Wallet", "Аксессуары", "One Size", "8", 49990, None, "", "wallet"),
    (1498, "Chrome Hearts", "Cap", "Головные уборы", "One Size", "9", 37990, 44490, "", ""),
    (1489, "Acne Studios", "Logo Longsleeve", "Лонгсливы", "L", "9", 21990, None, "", ""),
    (1485, "Saint Laurent", "Sneakers", "Обувь", "44", "9", 25990, None, "полный комплект", ""),
    (1484, "Maison Margiela", "Logo Hoodie", "Худи", "44 (M-L)", "9", 14990, None, "", ""),
    (1481, "Valentino Garavani", "Sneakers", "Обувь", "44", "10", 22990, None, "", ""),
    (1470, "Chrome Hearts", "Vine Dagger Nylon Holo Wallet", "Аксессуары", "One Size", "9", 46990, None, "", "wallet"),
    (1295, "Louis Vuitton", "Bag", "Сумки", "One Size", "7.5", 14990, None, "", ""),
    (1292, "Maison Margiela", "Pants", "Брюки и джинсы", "48 (M-L)", "9.5", 11990, None, "", ""),
    (1290, "Maison Margiela", "Hoodie", "Худи", "L (50)", "9", 14990, None, "", ""),
    (1285, "Maison Margiela", "Upside Logo T-Shirt", "Футболки", "M", "9", 14990, None, "", ""),
    (1283, "Gucci", "«Blind For Love» T-Shirt", "Футболки", "XL (L-XL)", "9.5", 11990, None, "", ""),
    (1281, "Maison Margiela", "Logo T-Shirt", "Футболки", "XL", "9", 10990, 16990, "", ""),
    (1279, "Saint Michael", "Japanese Sign T-Shirt", "Футболки", "L (L-XL)", "9.5", 15555, None, "", ""),
    (1274, "Acne Studios", "Small Logo Hoodie", "Худи", "L (L-XL)", "9", 17990, None, "", ""),
    (985, "Celine", "Logo Hoodie", "Худи", "L (M-L)", "10", 40000, None, "", ""),
    (982, "Project G/R", "«Beware Of God» 25SS Zip Hoodie", "Худи", "2 (M-L)", "new", 18000, None, "новое с бирками", "zip"),
    (976, "Alice Hollywood", "Cap", "Головные уборы", "One Size", "new", 15000, None, "", ""),
]


# Вещи под заказ из подборок #подзаказ (посты 578 и 596, Южная Корея; цены без учёта доставки).
# Номер поста не ставим: подборка — один альбом на несколько вещей.
# (бренд, название, категория, размер, цена, эскиз, пост-подборка)
PREORDER = [
    ("Polo Ralph Lauren", "Quarter Zip", "Лонгсливы", "L", 3000, "longsleeve", 578),
    ("Miu Miu", "Cardholder", "Аксессуары", "One Size", 10800, "wallet", 578),
    ("Maison Margiela", "Tabi", "Обувь", "40", 24600, "", 578),
    ("Project G/R", "Polo Shirt", "Футболки", "1", 18590, "", 578),
    ("1017 ALYX 9SM", "Hoodie", "Худи", "M", 8950, "", 578),
    ("Golden Goose", "Sneakers", "Обувь", "40", 15300, "", 596),
    ("Mastermind x Carhartt", "Jacket", "Куртки", "M", 26300, "", 596),
    ("Sporty & Rich", "Longsleeve", "Лонгсливы", "S", 4800, "", 596),
    ("Stone Island", "Reflective Coat", "Куртки", "L", 24570, "", 596),
    ("Chrome Hearts", "Necklace", "Аксессуары", "One Size", 20790, "bracelet", 596),
]

FAQ = [
    ("Как купить вещь из наличия?",
     "Добавьте вещь в корзину и оформите заказ — консультант @{admin} свяжется с вами, подтвердит наличие и пришлёт реквизиты. Или нажмите «заказать в telegram» на карточке: сообщение с названием, размером и ценой наберётся само.", True),
    ("Можно заказать вещь, которой нет в наличии?",
     "Да. Привозим под заказ из Китая и Южной Кореи. Оставьте заявку на странице «под заказ» или пришлите консультанту фото и размер. Цены в подборках «под заказ» действуют 7 дней и указываются без учёта доставки.", True),
    ("Что значит «состояние 9/10»?",
     "Это оценка состояния вещи по 10-балльной шкале. Она указана на каждой карточке, а живые фото есть в посте канала по ссылке «фото в канале».", True),
    ("Можно продать свою вещь?",
     "Да: выкупим её или возьмём на реализацию. Заполните заявку на странице «продать».", True),
    ("Где почитать отзывы?",
     "Отзывы и ответы на частые вопросы собраны в закреплённых сообщениях канала https://t.me/{channel}", False),
    ("Сколько стоит и сколько идёт доставка под заказ?",
     "Из Китая: обычный шип — 900 ₽ за кг, 15–18 дней до Москвы; авиа шип — 3 400 ₽ за кг, 2–4 дня до Москвы. Из Южной Кореи расчёт индивидуальный — напишите консультанту.", True),
    ("Как доставляете по России?",
     "Из Москвы отправляем СДЭКом или Яндекс Доставкой — до пункта выдачи или по адресу. Доставку по России оплачивает покупатель.", True),
    ("Как оплатить заказ?",
     "Принимаем рубли, доллары и юани: российские карты, криптовалюту и Alipay. Реквизиты присылает консультант после подтверждения заказа.", False),
]


class Command(BaseCommand):
    help = "Заполняет сайт демо-данными из канала IBUY"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="удалить каталог и FAQ перед заполнением")

    @transaction.atomic
    def handle(self, *args, reset=False, **opts):
        if reset:
            Product.objects.all().delete()
            Brand.objects.all().delete()
            Category.objects.all().delete()
            FaqItem.objects.all().delete()

        cats = {}
        for i, (name, sketch) in enumerate(CATEGORIES):
            cats[name], _ = Category.objects.get_or_create(name=name, defaults={"sketch": sketch, "sort_order": i})

        created = 0
        # от старых постов к новым, чтобы «сначала новые» совпадало с каналом
        for post, brand, title, cat, size, cond, price, old, note, sketch in reversed(ITEMS):
            if Product.objects.filter(tg_post_id=post).exists():
                continue
            b = Brand.objects.get_or_create(name=brand)[0] if brand else None
            p = Product.objects.create(
                title=title, brand=b, category=cats[cat], price=price, old_price=old,
                is_new=cond == "new", condition=None if cond == "new" else Decimal(cond),
                condition_note=note, sketch=sketch, tg_post_id=post, is_featured=post >= 1700,
            )
            Variant.objects.create(product=p, size=size, stock=40 if post == 1732 else 1)
            created += 1

        made = 0
        for brand, title, cat, size, price, sketch, post in reversed(PREORDER):
            b = Brand.objects.get_or_create(name=brand)[0]
            p, created_ = Product.objects.get_or_create(
                title=title, brand=b, kind=Product.Kind.ORDER,
                defaults={"category": cats[cat], "price": price, "sketch": sketch, "origin": Product.Origin.KOREA,
                          "description": f"Из подборки «под заказ» (пост {post} в канале). Цена без учёта доставки, действует 7 дней."},
            )
            if created_:
                Variant.objects.create(product=p, size=size, stock=1)
                made += 1

        from django.conf import settings
        for i, (q, a, home) in enumerate(FAQ):
            FaqItem.objects.get_or_create(question=q, defaults={
                "answer": a.format(admin=settings.IBUY["TG_ADMIN"], channel=settings.IBUY["TG_CHANNEL"]),
                "sort_order": i, "on_home": home,
            })

        self.stdout.write(self.style.SUCCESS(
            f"Готово: +{created} в наличии, +{made} под заказ; всего {Product.objects.count()} товаров, {Brand.objects.count()} брендов."
        ))
