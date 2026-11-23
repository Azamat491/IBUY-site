from django.urls import path

from . import views

app_name = "leads"

urlpatterns = [
    path("order/", views.order_request, name="order"),
    path("sell/", views.sell_request, name="sell"),
]
