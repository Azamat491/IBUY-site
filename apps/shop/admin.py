from django.contrib import admin
from django.utils.html import format_html

from .models import Brand, Category, Collection, Product, ProductImage, Variant


class VariantInline(admin.TabularInline):
    model = Variant
    extra = 1


class ImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3
    fields = ("preview", "image", "alt", "sort_order")
    readonly_fields = ("preview",)

    @admin.display(description="")
    def preview(self, obj):
        if obj.pk and obj.image:
            return format_html('<img src="{}" style="height:64px;border-radius:6px">', obj.image.url)
        return ""


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("thumb", "full_title", "price_display", "sizes", "status", "is_published", "is_featured", "created")
    list_display_links = ("thumb", "full_title")
    list_editable = ("status", "is_published", "is_featured")
    list_filter = ("status", "is_published", "category", "brand", "collection")
    search_fields = ("title", "brand__name", "description", "tg_post_id")
    autocomplete_fields = ("brand",)
    inlines = (VariantInline, ImageInline)
    actions = ("mark_sold", "mark_available")
    save_on_top = True
    fieldsets = (
        (None, {"fields": ("brand", "title", "category", "collection", "description")}),
        ("Цена", {"fields": (("price", "old_price"),)}),
        ("Состояние", {"fields": (("condition", "is_new"), "condition_note", "measurements")}),
        ("Публикация", {"fields": (("status", "is_published", "is_featured"), "tg_post_id", "sketch", "slug")}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("brand").prefetch_related("images", "variants")

    @admin.display(description="")
    def thumb(self, obj):
        img = obj.main_image
        if img:
            return format_html('<img src="{}" style="height:48px;width:48px;object-fit:cover;border-radius:6px">', img.image.url)
        return "—"

    @admin.display(description="цена", ordering="price")
    def price_display(self, obj):
        s = f"{obj.price:,} ₽".replace(",", " ")
        return format_html("{} <s style='color:#999'>{}</s>", s, f"{obj.old_price:,}".replace(",", " ")) if obj.old_price else s

    @admin.display(description="размеры")
    def sizes(self, obj):
        return ", ".join(f"{v.size} ({v.stock})" for v in obj.variants.all()) or "—"

    @admin.action(description="Отметить как проданные")
    def mark_sold(self, request, qs):
        qs.update(status=Product.Status.SOLD)

    @admin.action(description="Вернуть в наличие")
    def mark_available(self, request, qs):
        qs.update(status=Product.Status.AVAILABLE)


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_featured")
    list_editable = ("is_featured",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "sketch", "sort_order")
    list_editable = ("sort_order",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ("name", "year", "is_active", "sort_order")
    list_editable = ("is_active", "sort_order")
    prepopulated_fields = {"slug": ("name",)}
