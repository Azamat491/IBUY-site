from django.shortcuts import redirect, render
from django.utils.html import escape

from apps.orders.telegram import notify

from .forms import LeadForm
from .models import Lead

PAGES = {
    Lead.Kind.ORDER: "leads/order.html",
    Lead.Kind.SELL: "leads/sell.html",
}


def lead_view(request, kind):
    form = LeadForm(request.POST or None, request.FILES or None, kind=kind,
                    initial={"item": request.GET.get("item", "")})
    if request.method == "POST" and form.is_valid():
        lead = form.save()
        notify(lead_message(request, lead))
        return redirect(f"{request.path}?sent=1")
    return render(request, PAGES[kind], {"form": form, "sent": request.GET.get("sent") == "1"})


def lead_message(request, lead):
    icon = "✈️" if lead.kind == Lead.Kind.ORDER else "♻️"
    rows = [
        f"{icon} <b>Заявка: {lead.get_kind_display()}</b>",
        f"Вещь: {escape(lead.item)}",
        f"Размер: {escape(lead.size) or '—'}",
        f"Цена/бюджет: {escape(lead.budget) or '—'}",
        f"Комментарий: {escape(lead.comment) or '—'}",
        f"Имя: {escape(lead.name)}",
        f"Контакт: {escape(lead.contact)}",
    ]
    if lead.photo:
        rows.append(f"Фото: {request.build_absolute_uri(lead.photo.url)}")
    rows.append(request.build_absolute_uri(f"/admin/leads/lead/{lead.pk}/change/"))
    return "\n".join(rows)


def order_request(request):
    return lead_view(request, Lead.Kind.ORDER)


def sell_request(request):
    return lead_view(request, Lead.Kind.SELL)
