from django.db import models
from django.urls import reverse
from django.utils.crypto import get_random_string


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "новый"
        CONFIRMED = "confirmed", "подтверждён"
        PAID = "paid", "оплачен"
        SHIPPED = "shipped", "отправлен"
        DONE = "done", "получен"
        CANCELLED = "cancelled", "отменён"

    class Delivery(models.TextChoices):
        CDEK = "cdek", "СДЭК — пункт выдачи"
        CDEK_COURIER = "cdek_courier", "СДЭК — курьер"
        POST = "post", "Почта России"
        PICKUP = "pickup", "Самовывоз / встреча"

    number = models.CharField("номер", max_length=12, unique=True, editable=False)
    token = models.CharField(max_length=24, editable=False)
    status = models.CharField("статус", max_length=12, choices=Status.choices, default=Status.NEW)

    name = models.CharField("имя", max_length=120)
    phone = models.CharField("телефон", max_length=40)
    telegram = models.CharField("telegram", max_length=64, blank=True)
    delivery = models.CharField("доставка", max_length=16, choices=Delivery.choices, default=Delivery.CDEK)
    city = models.CharField("город", max_length=120, blank=True)
    address = models.CharField("адрес / пункт выдачи", max_length=255, blank=True)
    comment = models.TextField("комментарий", blank=True)

    total = models.PositiveIntegerField("сумма, ₽", default=0)
    manager_note = models.TextField("заметка менеджера", blank=True)
    created = models.DateTimeField("создан", auto_now_add=True)
    updated = models.DateTimeField("изменён", auto_now=True)

    class Meta:
        ordering = ("-created",)
        verbose_name = "заказ"
        verbose_name_plural = "заказы"

    def __str__(self):
        return f"Заказ {self.number}"

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = self._new_number()
        if not self.token:
            self.token = get_random_string(24)
        super().save(*args, **kwargs)

    @classmethod
    def _new_number(cls):
        while True:
            n = "IB-" + get_random_string(6, "ABCDEFGHJKLMNPQRSTUVWXYZ23456789")
            if not cls.objects.filter(number=n).exists():
                return n

    def get_absolute_url(self):
        return reverse("orders:done", args=[self.number, self.token])


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey("shop.Product", null=True, on_delete=models.SET_NULL, verbose_name="товар")
    variant = models.ForeignKey("shop.Variant", null=True, on_delete=models.SET_NULL)
    title = models.CharField("название", max_length=255)
    size = models.CharField("размер", max_length=60, blank=True)
    price = models.PositiveIntegerField("цена, ₽")
    qty = models.PositiveIntegerField("кол-во", default=1)

    class Meta:
        verbose_name = "позиция"
        verbose_name_plural = "позиции"

    def __str__(self):
        return self.title

    @property
    def total(self):
        return self.price * self.qty
