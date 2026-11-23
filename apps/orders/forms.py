import re

from django import forms

from .models import Order


class CheckoutForm(forms.ModelForm):
    agree = forms.BooleanField(
        label="Согласен на обработку персональных данных",
        error_messages={"required": "Нужно ваше согласие, чтобы мы могли связаться с вами"},
    )

    class Meta:
        model = Order
        fields = ("name", "phone", "telegram", "delivery", "city", "address", "comment")
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel", "placeholder": "+7 900 000-00-00"}),
            "telegram": forms.TextInput(attrs={"placeholder": "@username", "autocapitalize": "off"}),
            "city": forms.TextInput(attrs={"autocomplete": "address-level2"}),
            "address": forms.TextInput(attrs={"autocomplete": "street-address"}),
            "comment": forms.Textarea(attrs={"rows": 3}),
            "delivery": forms.RadioSelect,
        }
        labels = {"telegram": "Telegram (необязательно)", "comment": "Комментарий (необязательно)"}

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        digits = re.sub(r"\D", "", phone)
        if not 10 <= len(digits) <= 15:
            raise forms.ValidationError("Проверьте номер: например, +7 900 000-00-00")
        return phone

    def clean_telegram(self):
        tg = self.cleaned_data.get("telegram", "").strip().lstrip("@")
        if tg and not re.fullmatch(r"[A-Za-z0-9_]{4,32}", tg):
            raise forms.ValidationError("Ник в Telegram: латиница, цифры и _, от 4 символов")
        return tg

    def clean(self):
        data = super().clean()
        if data.get("delivery") != Order.Delivery.PICKUP:
            if not data.get("city"):
                self.add_error("city", "Укажите город")
            if not data.get("address"):
                self.add_error("address", "Укажите адрес или пункт выдачи")
        return data
