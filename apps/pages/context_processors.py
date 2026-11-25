from django.conf import settings

from apps.shop.models import Category

NAV = [
    ("shop:catalog", "наличие"),
    ("shop:preorder", "под заказ"),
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
    }
