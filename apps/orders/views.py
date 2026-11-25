from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.html import escape

from apps.cart.cart import Cart
from apps.shop.models import Variant
from apps.shop.templatetags.ibuy import rub

from .forms import CheckoutForm
from .models import Order, OrderItem
from .telegram import notify


def checkout(request):
    cart = Cart(request)
    lines = cart.lines()
    if not lines:
        return redirect("cart:detail")

    form = CheckoutForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            order = place_order(form, lines)
        except OutOfStock as e:
            messages.error(request, f"Пока вы оформляли заказ, «{e}» купили. Проверьте корзину.")
            return redirect("cart:detail")
        cart.clear()
        notify(order_message(request, order))
        return redirect(order)

    return render(request, "orders/checkout.html", {"form": form, "lines": lines, "total": Cart.total(lines)})


class OutOfStock(Exception):
    pass


@transaction.atomic
def place_order(form, lines):
    order = form.save(commit=False)
    order.save()
    total = 0
    for line in lines:
        v = Variant.objects.select_for_update().select_related("product").get(pk=line["variant"].pk)
        if not v.product.is_available or (not v.product.is_preorder and v.stock < line["qty"]):
            raise OutOfStock(v.product.full_title)
        if not v.product.is_preorder:  # вещи под заказ выкупаем после оплаты — остаток не списываем
            v.stock -= line["qty"]
            v.save(update_fields=["stock"])
            v.product.refresh_status()
        OrderItem.objects.create(order=order, product=v.product, variant=v, title=v.product.full_title,
                                 size=v.size, price=v.product.price, qty=line["qty"])
        total += v.product.price * line["qty"]
    order.total = total
    order.save(update_fields=["total"])
    return order


def order_message(request, order):
    items = "\n".join(
        f"• {escape(i.title)} — {escape(i.size)} × {i.qty} = {rub(i.total)}"
        + (" (под заказ)" if i.product and i.product.is_preorder else "")
        for i in order.items.all()
    )
    tg = f"@{order.telegram}" if order.telegram else "—"
    admin_url = request.build_absolute_uri(f"/admin/orders/order/{order.pk}/change/")
    return (
        f"🛒 <b>Новый заказ {order.number}</b>\n\n{items}\n\n<b>Итого: {rub(order.total)}</b>\n\n"
        f"Имя: {escape(order.name)}\nТелефон: {escape(order.phone)}\nTelegram: {escape(tg)}\n"
        f"Доставка: {order.get_delivery_display()}, {escape(order.city)} {escape(order.address)}\n"
        f"Комментарий: {escape(order.comment) or '—'}\n\n{admin_url}"
    )


def done(request, number, token):
    order = get_object_or_404(Order.objects.prefetch_related("items"), number=number, token=token)
    return render(request, "orders/done.html", {"order": order})
