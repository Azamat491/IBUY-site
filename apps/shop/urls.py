from django.urls import path

from . import views

app_name = "shop"

urlpatterns = [
    path("catalog/", views.catalog, name="catalog"),
    path("preorder/", views.preorder, name="preorder"),
    path("catalog/<slug:category_slug>/", views.catalog, name="category"),
    path("brands/", views.brands, name="brands"),
    path("brands/<slug:brand_slug>/", views.catalog, name="brand"),
    path("item/<slug:slug>/", views.product_detail, name="product"),
]
