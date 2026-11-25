from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from apps.shop.models import Product
from apps.shop.views import with_cards

from . import store


def favorites(request):
    wanted = store.ids(request)
    products = {p.pk: p for p in with_cards(Product.objects.published().filter(pk__in=wanted))}
    # Порядок — как добавляли (последние сверху); исчезнувшие товары тихо пропускаем.
    items = [products[i] for i in wanted if i in products]
    return render(request, "favorites/list.html", {"products": items})


@require_POST
def toggle(request):
    product = get_object_or_404(Product.objects.published(), pk=request.POST.get("product"))
    active = store.toggle(request, product.pk)
    if request.headers.get("x-requested-with") == "fetch":
        return JsonResponse({"ok": True, "active": active, "count": len(store.ids(request))})
    back = request.POST.get("next") or request.headers.get("referer") or "/"
    if not url_has_allowed_host_and_scheme(back, {request.get_host()}, request.is_secure()):
        back = "/"
    return redirect(back)
