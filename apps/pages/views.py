from django.db.models import Count, Min
from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET

from apps.shop.models import Brand, Product
from apps.shop.views import with_cards

from .models import FaqItem


def home(request):
    available = Product.objects.available()
    stats = available.aggregate(n=Count("id"), lo=Min("price"))
    return render(request, "pages/home.html", {
        "fresh": with_cards(available.order_by("-is_featured", "-created"))[:8],
        "sale": with_cards(available.filter(old_price__isnull=False))[:4],
        "preorder": with_cards(Product.objects.preorder().order_by("-is_featured", "-created"))[:4],
        "brands": Brand.objects.filter(is_featured=True, products__isnull=False).distinct(),
        "faq": FaqItem.objects.filter(is_published=True, on_home=True)[:6],
        "stats": stats,
        "hero_bars": HERO_BARS,
    })


# Штрихи, «вытекающие» из буквы I, как на визитке: (x, ширина) в координатах логотипа.
HERO_BARS = [(70, 15), (90, 10), (107, 8), (123, 5), (138, 3), (151, 2), (163, 6), (177, 7), (191, 11), (207, 15)]


def faq(request):
    return render(request, "pages/faq.html", {"faq": FaqItem.objects.filter(is_published=True)})


def static_page(template):
    def view(request):
        return render(request, template)
    view.__name__ = template.replace("/", "_").replace(".html", "")
    return view


@require_GET
def robots_txt(request):
    sitemap = request.build_absolute_uri("/sitemap.xml")
    body = f"User-agent: *\nDisallow: /admin/\nDisallow: /cart/\nDisallow: /checkout/\n\nSitemap: {sitemap}\n"
    return HttpResponse(body, content_type="text/plain")


def page_not_found(request, exception=None):
    return render(request, "404.html", status=404)
