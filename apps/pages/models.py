from django.db import models


class FaqItem(models.Model):
    question = models.CharField("вопрос", max_length=255)
    answer = models.TextField("ответ", help_text="Можно использовать простые ссылки и переносы строк")
    sort_order = models.PositiveSmallIntegerField("порядок", default=0)
    is_published = models.BooleanField("показывать", default=True)
    on_home = models.BooleanField("на главной", default=False)

    class Meta:
        ordering = ("sort_order", "id")
        verbose_name = "вопрос FAQ"
        verbose_name_plural = "FAQ"

    def __str__(self):
        return self.question
