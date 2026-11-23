from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.shop.models import Brand, Category, Collection, Product


class StaticSitemap(Sitemap):
    changefreq = "weekly"

    def items(self):
        return ["pages:home", "shop:catalog", "shop:brands", "shop:collections", "leads:order", "leads:sell",
                "pages:faq", "pages:delivery", "pages:about", "pages:contacts", "pages:size_guide"]

    def location(self, item):
        return reverse(item)


class ProductSitemap(Sitemap):
    changefreq = "daily"

    def items(self):
        return Product.objects.available()

    def lastmod(self, obj):
        return obj.updated


class SimpleSitemap(Sitemap):
    def __init__(self, model, **filters):
        self.model, self.filters = model, filters

    def items(self):
        return self.model.objects.filter(**self.filters)


SITEMAPS = {
    "static": StaticSitemap,
    "products": ProductSitemap,
    "categories": SimpleSitemap(Category),
    "brands": SimpleSitemap(Brand),
    "collections": SimpleSitemap(Collection, is_active=True),
}
