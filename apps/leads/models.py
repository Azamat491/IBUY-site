from django.db import models


class Lead(models.Model):
    class Kind(models.TextChoices):
        ORDER = "order", "под заказ"
        SELL = "sell", "выкуп / реализация"

    class Status(models.TextChoices):
        NEW = "new", "новая"
        IN_WORK = "work", "в работе"
        DONE = "done", "закрыта"

    kind = models.CharField("тип", max_length=8, choices=Kind.choices)
    status = models.CharField("статус", max_length=8, choices=Status.choices, default=Status.NEW)
    item = models.CharField("вещь / ссылка", max_length=500)
    size = models.CharField("размер", max_length=60, blank=True)
    budget = models.CharField("бюджет / желаемая цена", max_length=60, blank=True)
    comment = models.TextField("комментарий", blank=True)
    photo = models.ImageField("фото", upload_to="leads/%Y/%m/", blank=True)
    name = models.CharField("имя", max_length=120)
    contact = models.CharField("контакт (telegram или телефон)", max_length=120)
    created = models.DateTimeField("создана", auto_now_add=True)

    class Meta:
        ordering = ("-created",)
        verbose_name = "заявка"
        verbose_name_plural = "заявки"

    def __str__(self):
        return f"{self.get_kind_display()}: {self.item[:60]}"
