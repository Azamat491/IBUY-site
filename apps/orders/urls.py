from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("", views.checkout, name="checkout"),
    path("done/<str:number>/<str:token>/", views.done, name="done"),
]
