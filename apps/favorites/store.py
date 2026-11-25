"""Избранное в сессии посетителя: список id товаров (новые — в начале)."""

KEY = "favorites"
LIMIT = 200


def ids(request):
    return [int(x) for x in request.session.get(KEY, [])]


def toggle(request, product_id):
    """Добавляет или убирает товар. Возвращает True, если товар теперь в избранном."""
    current = ids(request)
    if product_id in current:
        current.remove(product_id)
        active = False
    else:
        current.insert(0, product_id)
        active = True
    request.session[KEY] = current[:LIMIT]
    request.session.modified = True
    return active
