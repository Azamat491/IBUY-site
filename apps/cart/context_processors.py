from django.conf import settings


def cart(request):
    data = request.session.get(settings.CART_SESSION_KEY) or {}
    return {"cart_count": sum(data.values())}
