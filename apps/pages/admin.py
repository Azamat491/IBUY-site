from django.contrib import admin

from .models import FaqItem


@admin.register(FaqItem)
class FaqAdmin(admin.ModelAdmin):
    list_display = ("question", "sort_order", "is_published", "on_home")
    list_editable = ("sort_order", "is_published", "on_home")
