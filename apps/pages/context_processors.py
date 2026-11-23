from django.conf import settings

from apps.shop.models import Category, Collection

NAV = [
    ("shop:catalog", "наличие"),
    ("leads:order", "под заказ"),
    ("shop:collections", "мерч"),
    ("leads:sell", "продать"),
    ("pages:faq", "вопросы"),
]


def site(request):
    ibuy = settings.IBUY
    return {
        "TG_CHANNEL": ibuy["TG_CHANNEL"],
        "TG_ADMIN": ibuy["TG_ADMIN"],
        "TG_CHANNEL_URL": f"https://t.me/{ibuy['TG_CHANNEL']}",
        "TG_ADMIN_URL": f"https://t.me/{ibuy['TG_ADMIN']}",
        "NAV": NAV,
        "nav_categories": Category.objects.all(),
        "nav_collections": Collection.objects.filter(is_active=True),
    }
