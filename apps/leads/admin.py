from django.contrib import admin
from django.utils.html import format_html

from .models import Lead


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("created", "kind", "item_short", "size", "budget", "name", "contact", "status")
    list_editable = ("status",)
    list_filter = ("kind", "status", "created")
    search_fields = ("item", "name", "contact", "comment")
    readonly_fields = ("created", "photo_preview")

    @admin.display(description="вещь")
    def item_short(self, obj):
        return obj.item[:70]

    @admin.display(description="превью")
    def photo_preview(self, obj):
        return format_html('<img src="{}" style="max-height:240px">', obj.photo.url) if obj.photo else "—"
