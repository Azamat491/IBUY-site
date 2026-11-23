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


class Collection(models.Model):
    """Собственные коллекции и дропы, например IBUY × =DDAPE."""

    name = models.CharField("название", max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    subtitle = models.CharField("подзаголовок", max_length=200, blank=True)
    description = models.TextField("описание", blank=True)
    year = models.PositiveSmallIntegerField("год", null=True, blank=True)
    cover = models.ImageField("обложка", upload_to="collections/", blank=True)
    is_active = models.BooleanField("показывать на сайте", default=True)
    sort_order = models.PositiveSmallIntegerField("порядок", default=0)

    class Meta:
        ordering = ("sort_order", "-year", "name")
        verbose_name = "коллекция / дроп"
        verbose_name_plural = "коллекции и дропы"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("shop:collection", args=[self.slug])


class ProductQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)

    def available(self):
        return self.published().filter(status=Product.Status.AVAILABLE)

    def visible(self):
        """Наличие + анонсы дропов."""
        return self.published().filter(status__in=[Product.Status.AVAILABLE, Product.Status.SOON])


class Product(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "в наличии"
        SOON = "soon", "скоро в продаже"
        RESERVED = "reserved", "забронировано"
        SOLD = "sold", "продано"

    title = models.CharField("название", max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    brand = models.ForeignKey(Brand, verbose_name="бренд", null=True, blank=True,
                              on_delete=models.SET_NULL, related_name="products")
    category = models.ForeignKey(Category, verbose_name="категория", null=True, blank=True,
                                 on_delete=models.SET_NULL, related_name="products")
    collection = models.ForeignKey(Collection, verbose_name="коллекция", null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="products",
                                   help_text="Заполняйте только для собственного мерча и дропов")
    description = models.TextField("описание", blank=True)

    price = models.PositiveIntegerField("цена, ₽", default=0, help_text="Для статуса «скоро в продаже» можно оставить 0")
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
    def is_soon(self):
        return self.status == self.Status.SOON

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
        """Помечает товар проданным, если закончились все размеры."""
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
