from django.db import models
from django.urls import reverse
from django.utils.text import slugify


def unique_slug(instance, value, field="slug"):
    """Латинский slug (кириллица транслитерируется) с суффиксом при совпадении."""
    base = slugify(translit(value))[:180] or "item"
    slug, n = base, 2
    model = type(instance)
    while model.objects.filter(**{field: slug}).exclude(pk=instance.pk).exists():
        slug, n = f"{base}-{n}", n + 1
    return slug


_TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
               "a b v g d e e zh z i y k l m n o p r s t u f h ts ch sh sch  y  e yu ya".split(" ")))


def translit(s):
    return "".join(_TR.get(c, c) if c.lower() == c else _TR.get(c.lower(), c).capitalize() for c in s)


# Технический эскиз, который показывается, пока у товара нет фото.
SKETCHES = [
    ("tee", "Футболка"),
    ("longsleeve", "Лонгслив"),
    ("hoodie", "Худи"),
    ("zip", "Зип-худи"),
    ("jacket", "Куртка"),
    ("pants", "Брюки / джинсы"),
    ("shoe", "Обувь"),
    ("bag", "Сумка"),
    ("cap", "Кепка"),
    ("wallet", "Кошелёк"),
    ("belt", "Ремень"),
    ("watch", "Часы"),
    ("glasses", "Очки"),
    ("bracelet", "Украшение"),
]


class Brand(models.Model):
    name = models.CharField("название", max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField("описание", blank=True)
    is_featured = models.BooleanField("показывать в бегущей строке", default=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "бренд"
        verbose_name_plural = "бренды"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("shop:brand", args=[self.slug])


class Category(models.Model):
    name = models.CharField("название", max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    sketch = models.CharField("эскиз по умолчанию", max_length=20, choices=SKETCHES, default="tee")
    sort_order = models.PositiveSmallIntegerField("порядок", default=0)

    class Meta:
        ordering = ("sort_order", "name")
        verbose_name = "категория"
        verbose_name_plural = "категории"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("shop:category", args=[self.slug])



class ProductQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)

    def buyable(self):
        """Всё, что можно купить: наличие и вещи под заказ."""
        return self.published().filter(status=Product.Status.AVAILABLE)

    def available(self):
        """Вещи в наличии."""
        return self.buyable().filter(kind=Product.Kind.STOCK)

    def preorder(self):
        """Вещи под заказ (выкупаем после оплаты)."""
        return self.buyable().filter(kind=Product.Kind.ORDER)



class Product(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "в наличии"
        RESERVED = "reserved", "забронировано"
        SOLD = "sold", "продано"

    class Kind(models.TextChoices):
        STOCK = "stock", "в наличии"
        ORDER = "order", "под заказ"

    class Origin(models.TextChoices):
        NONE = "", "—"
        CHINA = "cn", "Китай"
        KOREA = "kr", "Южная Корея"

    # Условия «под заказ» (цены в подборках действуют 7 дней, без учёта доставки).
    PREORDER_MAX_QTY = 5

    title = models.CharField("название", max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    brand = models.ForeignKey(Brand, verbose_name="бренд", null=True, blank=True,
                              on_delete=models.SET_NULL, related_name="products")
    category = models.ForeignKey(Category, verbose_name="категория", null=True, blank=True,
                                 on_delete=models.SET_NULL, related_name="products")
    description = models.TextField("описание", blank=True)

    price = models.PositiveIntegerField("цена, ₽")
    old_price = models.PositiveIntegerField("старая цена, ₽", null=True, blank=True,
                                            help_text="Если заполнено, товар показывается со скидкой")

    condition = models.DecimalField("состояние, из 10", max_digits=3, decimal_places=1,
                                    null=True, blank=True, help_text="Оставьте пустым для новых вещей")
    is_new = models.BooleanField("новая вещь", default=False)
    condition_note = models.CharField("комплектация / примечание", max_length=200, blank=True,
                                      help_text="Например: полный комплект с пыльником")
    measurements = models.TextField("замеры", blank=True,
                                    help_text="По строке на замер: «Длина: 72 см»")

    sketch = models.CharField("эскиз", max_length=20, choices=SKETCHES, blank=True,
                              help_text="Если пусто — берётся из категории")
    kind = models.CharField("тип", max_length=8, choices=Kind.choices, default=Kind.STOCK,
                            help_text="«Под заказ» — вещи, которые выкупаем после оплаты; показываются в разделе «Под заказ»")
    origin = models.CharField("откуда везём", max_length=2, choices=Origin.choices, blank=True, default="")
    status = models.CharField("статус", max_length=12, choices=Status.choices, default=Status.AVAILABLE)
    is_published = models.BooleanField("опубликован", default=True)
    is_featured = models.BooleanField("на главной", default=False)
    tg_post_id = models.PositiveIntegerField("номер поста в канале", null=True, blank=True,
                                             help_text="Для ссылки «фото в канале»: t.me/IBUYrussia/<номер>")

    created = models.DateTimeField("добавлен", auto_now_add=True)
    updated = models.DateTimeField("изменён", auto_now=True)

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ("-created",)
        indexes = [models.Index(fields=["status", "is_published", "-created"])]
        verbose_name = "товар"
        verbose_name_plural = "товары"

    def __str__(self):
        return self.full_title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.full_title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("shop:product", args=[self.slug])

    @property
    def full_title(self):
        if self.brand and not self.title.lower().startswith(self.brand.name.lower()):
            return f"{self.brand.name} {self.title}"
        return self.title

    @property
    def display_title(self):
        """Название без бренда в начале (бренд и так подписан над названием)."""
        title = self.title
        if title.startswith("D&G "):
            title = title[4:]
        if self.brand and title.lower().startswith(self.brand.name.lower() + " "):
            title = title[len(self.brand.name):].strip()
        return title or self.title

    @property
    def condition_label(self):
        if self.is_new:
            return "новое"
        if self.condition is None:
            return "уточняйте"
        from decimal import Decimal

        return f"{Decimal(str(self.condition)).normalize():f}".replace(".", ",") + "/10"

    @property
    def is_preorder(self):
        return self.kind == self.Kind.ORDER

    @property
    def discount(self):
        if self.old_price and self.old_price > self.price:
            return round((1 - self.price / self.old_price) * 100)
        return 0

    @property
    def sketch_kind(self):
        return self.sketch or (self.category.sketch if self.category else "tee")

    @property
    def main_image(self):
        imgs = getattr(self, "_prefetched_objects_cache", {}).get("images")
        if imgs is not None:
            return imgs[0] if imgs else None
        return self.images.first()

    @property
    def is_available(self):
        return self.status == self.Status.AVAILABLE

    @property
    def size_labels(self):
        return [v.size for v in self.variants.all()]

    def measurement_rows(self):
        rows = []
        for line in self.measurements.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                rows.append((k.strip(), v.strip()))
        return rows

    def refresh_status(self):
        """Помечает товар проданным, если закончились все размеры. Вещи под заказ не заканчиваются."""
        if self.is_preorder:
            return
        if self.status == self.Status.AVAILABLE and not self.variants.filter(stock__gt=0).exists():
            self.status = self.Status.SOLD
            self.save(update_fields=["status", "updated"])


class Variant(models.Model):
    """Размер товара. У ресейл-вещи обычно один размер и остаток 1."""

    product = models.ForeignKey(Product, related_name="variants", on_delete=models.CASCADE)
    size = models.CharField("размер", max_length=60, help_text="Например: 44 (29 см), L (M-L), One Size")
    stock = models.PositiveIntegerField("остаток", default=1)
    sort_order = models.PositiveSmallIntegerField("порядок", default=0)

    class Meta:
        ordering = ("sort_order", "id")
        verbose_name = "размер"
        verbose_name_plural = "размеры и остатки"

    @property
    def max_qty(self):
        """Сколько можно положить в корзину."""
        return self.product.PREORDER_MAX_QTY if self.product.is_preorder else self.stock

    def __str__(self):
        return f"{self.product} — {self.size}"


class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name="images", on_delete=models.CASCADE)
    image = models.ImageField("фото", upload_to="products/%Y/%m/")
    alt = models.CharField("подпись", max_length=200, blank=True)
    sort_order = models.PositiveSmallIntegerField("порядок", default=0)

    class Meta:
        ordering = ("sort_order", "id")
        verbose_name = "фото"
        verbose_name_plural = "фото"

    def __str__(self):
        return self.alt or self.image.name
