from django.conf import settings

from apps.shop.models import Product, Variant


class Cart:
    """Корзина в сессии: {variant_id: qty}."""

    def __init__(self, request):
        self.session = request.session
        self.data = self.session.get(settings.CART_SESSION_KEY) or {}

    def save(self):
        self.session[settings.CART_SESSION_KEY] = self.data
        self.session.modified = True

    def add(self, variant, qty=1):
        key = str(variant.pk)
        current = self.data.get(key, 0)
        if current >= variant.max_qty:
            return False
        new = min(current + qty, variant.max_qty)
        self.data[key] = new
        self.save()
        return True

    def set(self, variant, qty):
        key = str(variant.pk)
        qty = min(max(int(qty), 0), variant.max_qty)
        if qty:
            self.data[key] = qty
        else:
            self.data.pop(key, None)
        self.save()

    def remove(self, variant_id):
        self.data.pop(str(variant_id), None)
        self.save()

    def clear(self):
        self.data = {}
        self.save()

    def lines(self):
        """Строки корзины; недоступные позиции тихо убираются."""
        if not self.data:
            return []
        variants = (
            Variant.objects.filter(pk__in=self.data.keys())
            .select_related("product__brand", "product__category")
            .prefetch_related("product__images")
        )
        lines, changed = [], False
        for v in variants:
            qty = min(self.data[str(v.pk)], v.max_qty)
            if qty <= 0 or v.product.status != Product.Status.AVAILABLE or not v.product.is_published:
                self.data.pop(str(v.pk), None)
                changed = True
                continue
            if qty != self.data[str(v.pk)]:
                self.data[str(v.pk)] = qty
                changed = True
            lines.append({"variant": v, "product": v.product, "qty": qty, "total": v.product.price * qty})
        stale = set(self.data) - {str(v.pk) for v in variants}
        for k in stale:
            self.data.pop(k)
            changed = True
        if changed:
            self.save()
        return lines

    @property
    def count(self):
        return sum(self.data.values())

    @staticmethod
    def total(lines):
        return sum(line["total"] for line in lines)
