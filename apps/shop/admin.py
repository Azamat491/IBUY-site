from django import forms
from django.conf import settings
from django.contrib import admin, messages
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html

from .models import Brand, Category, Product, ProductImage, Variant
from .telegram import collect, parse_text, save_photos


class TelegramImportForm(forms.Form):
    post = forms.IntegerField(
        label="Номер поста", min_value=1,
        help_text="Цифры в конце ссылки на пост: t.me/IBUYrussia/<b>1713</b>. Можно вставить ссылку целиком.",
        widget=forms.TextInput(attrs={"autofocus": True, "placeholder": "1713 или https://t.me/IBUYrussia/1713"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.data.get("post"):
            data = self.data.copy()
            data["post"] = data["post"].rstrip("/").rsplit("/", 1)[-1].split("?")[0]
            self.data = data


def guess_brand(title):
    """Ищет в начале названия известный бренд. Возвращает (бренд, название без бренда)."""
    clean = title.replace("D&G ", "", 1) if title.startswith("D&G ") else title
    low = clean.lower()
    for b in sorted(Brand.objects.all(), key=lambda b: -len(b.name)):
        if low.startswith(b.name.lower() + " "):
            return b, clean[len(b.name):].strip()
    return None, title


# Подсказки размеров (выбрать из списка или вписать свой, например «44 (29 см)»).
SIZE_SUGGESTIONS = (
    ["One Size", "XXS", "XS", "S", "M", "L", "XL", "XXL", "XXXL"]
    + [f"{n}" for n in range(44, 58, 2)]          # одежда EU: 44–56
    + [f"{n}" for n in range(28, 37)]             # джинсы: 28–36
    + [f"{n}" for n in range(36, 47)]             # обувь EU: 36–46
)

# Состояние: «новое» или оценка по 10-балльной шкале.
CONDITION_CHOICES = [("new", "новое")] + [
    (str(v), f"{v:g}/10".replace(".", ",")) for v in [10, 9.5, 9, 8.5, 8, 7.5, 7, 6.5, 6, 5.5, 5]
]


class SizeInput(forms.TextInput):
    def __init__(self):
        super().__init__(attrs={"list": "ibuy-sizes", "placeholder": "выберите или впишите", "autocomplete": "off"})


class VariantInline(admin.TabularInline):
    model = Variant
    extra = 1

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "size":
            kwargs["widget"] = SizeInput()
        return super().formfield_for_dbfield(db_field, request, **kwargs)


class ProductForm(forms.ModelForm):
    condition_choice = forms.ChoiceField(label="Состояние", choices=CONDITION_CHOICES, initial="9")

    class Meta:
        model = Product
        exclude = ("condition", "is_new")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        p = self.instance
        if p.pk:
            if p.is_new or p.condition is None:
                self.initial["condition_choice"] = "new"
            else:
                value = f"{p.condition.normalize():f}"
                if value not in dict(CONDITION_CHOICES):
                    self.fields["condition_choice"].choices = CONDITION_CHOICES + [(value, f"{value}/10")]
                self.initial["condition_choice"] = value

    def save(self, commit=True):
        from decimal import Decimal

        choice = self.cleaned_data["condition_choice"]
        self.instance.is_new = choice == "new"
        self.instance.condition = None if choice == "new" else Decimal(choice)
        return super().save(commit)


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
    form = ProductForm
    change_form_template = "admin/shop/product/change_form.html"
    list_display = ("thumb", "full_title", "price_display", "sizes", "kind", "status", "is_published", "is_featured", "created")
    list_display_links = ("thumb", "full_title")
    list_editable = ("status", "is_published", "is_featured")
    list_filter = ("kind", "status", "is_published", "category", "brand", "origin")
    search_fields = ("title", "brand__name", "description", "tg_post_id")
    autocomplete_fields = ("brand",)
    inlines = (VariantInline, ImageInline)
    actions = ("mark_sold", "mark_available", "load_tg_photos")
    change_list_template = "admin/shop/product/change_list.html"
    save_on_top = True
    fieldsets = (
        (None, {"fields": (("kind", "origin"), "brand", "title", "category", "description")}),
        ("Цена", {"fields": (("price", "old_price"),)}),
        ("Состояние", {"fields": ("condition_choice", "condition_note", "measurements")}),
        ("Публикация", {"fields": (("status", "is_published", "is_featured"), "tg_post_id", "sketch", "slug")}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("brand").prefetch_related("images", "variants")

    def render_change_form(self, request, context, *args, **kwargs):
        context["size_suggestions"] = list(dict.fromkeys(SIZE_SUGGESTIONS))
        return super().render_change_form(request, context, *args, **kwargs)

    # --- Telegram ---------------------------------------------------------
    def get_urls(self):
        return [path("from-telegram/", self.admin_site.admin_view(self.import_view), name="shop_product_from_tg")] + super().get_urls()

    def import_view(self, request):
        """«Добавить из Telegram»: по номеру поста создаёт черновик товара с фото."""
        form = TelegramImportForm(request.POST or None)
        if request.method == "POST" and form.is_valid():
            pid = form.cleaned_data["post"]
            existing = Product.objects.filter(tg_post_id=pid).first()
            if existing:
                messages.warning(request, f"Пост {pid} уже на сайте — открыли этот товар.")
                return redirect(reverse("admin:shop_product_change", args=[existing.pk]))
            try:
                post = collect(settings.IBUY["TG_CHANNEL"], {pid}, max_pages=60).get(pid)
            except Exception as e:
                messages.error(request, f"Не удалось открыть канал: {e}")
            else:
                if post and post.text:
                    product = self.create_from_post(post)
                    n = save_photos(product, post.photos[:10])
                    messages.success(request, f"Товар создан из поста {pid}, фото: {n}. Проверьте поля и нажмите «Сохранить».")
                    return redirect(reverse("admin:shop_product_change", args=[product.pk]))
                messages.error(request, f"Пост {pid} не найден или в нём нет текста. Проверьте номер.")
        context = {**self.admin_site.each_context(request), "form": form, "title": "Добавить товар из Telegram",
                   "opts": self.model._meta, "channel": settings.IBUY["TG_CHANNEL"]}
        return TemplateResponse(request, "admin/shop/product/import_tg.html", context)

    @staticmethod
    def create_from_post(post):
        data = parse_text(post.text)
        brand, title = guess_brand(data["title"])
        category = Category.objects.filter(name=data["category"]).first()
        product = Product.objects.create(
            title=title or data["title"], brand=brand, category=category,
            price=data["price"] or 0, old_price=data["old_price"], condition=data["condition"],
            is_new=data["is_new"], condition_note=data["condition_note"][:200], description=data["description"],
            sketch=data["sketch"], tg_post_id=post.id,
            kind=Product.Kind.ORDER if data["preorder"] else Product.Kind.STOCK,
            origin=data["origin"] if data["preorder"] else "",
            # Без цены не публикуем — пусть менеджер проверит.
            is_published=bool(data["price"]),
        )
        Variant.objects.create(product=product, size=data["size"][:60], stock=1)
        return product

    @admin.action(description="Загрузить фото из Telegram (по номеру поста)")
    def load_tg_photos(self, request, qs):
        qs = qs.filter(tg_post_id__isnull=False)
        posts = collect(settings.IBUY["TG_CHANNEL"], set(qs.values_list("tg_post_id", flat=True))) if qs else {}
        total = 0
        for p in qs:
            if p.tg_post_id in posts:
                total += save_photos(p, posts[p.tg_post_id].photos[:10], replace=True)
        messages.success(request, f"Загружено фото: {total}.")

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        p = form.instance
        # Указали номер поста, а фото не добавили — подтянем их из канала сами.
        if p.tg_post_id and not p.images.exists():
            try:
                post = collect(settings.IBUY["TG_CHANNEL"], {p.tg_post_id}, max_pages=60).get(p.tg_post_id)
                n = save_photos(p, post.photos[:10]) if post else 0
                if n:
                    messages.info(request, f"Фото из поста {p.tg_post_id} загружены: {n}.")
            except Exception:
                messages.warning(request, "Не удалось загрузить фото из Telegram — добавьте их вручную.")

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

