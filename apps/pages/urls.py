from django.urls import path

from . import views

app_name = "pages"

urlpatterns = [
    path("", views.home, name="home"),
    path("faq/", views.faq, name="faq"),
    path("delivery/", views.static_page("pages/delivery.html"), name="delivery"),
    path("about/", views.static_page("pages/about.html"), name="about"),
    path("contacts/", views.static_page("pages/contacts.html"), name="contacts"),
    path("size-guide/", views.static_page("pages/size_guide.html"), name="size_guide"),
    path("legal/offer/", views.static_page("pages/offer.html"), name="offer"),
    path("legal/privacy/", views.static_page("pages/privacy.html"), name="privacy"),
]
