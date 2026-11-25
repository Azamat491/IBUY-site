from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST

from apps.shop.models import Variant

from .cart import Cart


def is_ajax(request):
    return request.headers.get("x-requested-with") == "fetch"


def cart_payload(request, cart, message=""):
    lines = cart.lines()
    return {
        "ok": True,
        "message": message,
        "count": cart.count,
        "total": Cart.total(lines),
        "drawer": render_to_string("cart/_drawer_body.html", {"lines": lines, "total": Cart.total(lines)}, request),
    }


def detail(request):
    cart = Cart(request)
    lines = cart.lines()
    return render(request, "cart/detail.html", {"lines": lines, "total": Cart.total(lines)})


@require_POST
def add(request):
    variant = get_object_or_404(Variant.objects.select_related("product"), pk=request.POST.get("variant"))
    cart = Cart(request)
    ok = variant.product.is_available and cart.add(variant)
    msg = "Добавлено в корзину" if ok else "Больше этого размера нет в наличии"
    if is_ajax(request):
        payload = cart_payload(request, cart, msg)
        payload["ok"] = ok
        return JsonResponse(payload)
    return redirect("cart:detail")


@require_POST
def update(request):
    variant = get_object_or_404(Variant, pk=request.POST.get("variant"))
    cart = Cart(request)
    cart.set(variant, request.POST.get("qty", 0))
    if is_ajax(request):
        return JsonResponse(cart_payload(request, cart))
    return redirect("cart:detail")


def drawer(request):
    return JsonResponse(cart_payload(request, Cart(request)))
