from django.contrib import admin

from .models import Order, OrderItem


class ItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "title", "size", "price", "qty")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "created", "name", "phone", "telegram_link", "total", "delivery", "status")
    list_editable = ("status",)
    list_filter = ("status", "delivery", "created")
    search_fields = ("number", "name", "phone", "telegram")
    readonly_fields = ("number", "created", "total")
    inlines = (ItemInline,)
    fieldsets = (
        (None, {"fields": (("number", "created"), "status", "total")}),
        ("Покупатель", {"fields": ("name", "phone", "telegram")}),
        ("Доставка", {"fields": ("delivery", "city", "address", "comment")}),
        ("Для менеджера", {"fields": ("manager_note",)}),
    )

    @admin.display(description="telegram")
    def telegram_link(self, obj):
        from django.utils.html import format_html

        return format_html('<a href="https://t.me/{0}" target="_blank">@{0}</a>', obj.telegram) if obj.telegram else "—"
