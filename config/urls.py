from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.pages.sitemaps import SITEMAPS
from apps.pages.views import robots_txt

admin.site.site_header = "IBUY — управление магазином"
admin.site.site_title = "IBUY"
admin.site.index_title = "Магазин"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("cart/", include("apps.cart.urls")),
    path("favorites/", include("apps.favorites.urls")),
    path("checkout/", include("apps.orders.urls")),
    path("", include("apps.leads.urls")),
    path("", include("apps.shop.urls")),
    path("", include("apps.pages.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="sitemap"),
    path("robots.txt", robots_txt),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "apps.pages.views.page_not_found"
