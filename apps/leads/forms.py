from django import forms

from .models import Lead


class LeadForm(forms.ModelForm):
    agree = forms.BooleanField(
        label="Согласен на обработку персональных данных",
        error_messages={"required": "Нужно ваше согласие, чтобы мы могли связаться с вами"},
    )

    class Meta:
        model = Lead
        fields = ("item", "size", "budget", "comment", "photo", "name", "contact")
        widgets = {
            "item": forms.TextInput(attrs={"placeholder": "ссылка или название модели", "autocomplete": "off"}),
            "size": forms.TextInput(attrs={"placeholder": "M, 43, 52", "autocomplete": "off"}),
            "budget": forms.TextInput(attrs={"placeholder": "необязательно", "inputmode": "numeric"}),
            "comment": forms.Textarea(attrs={"rows": 3, "placeholder": "цвет, срок, вопросы"}),
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "contact": forms.TextInput(attrs={"placeholder": "@username или +7 900 000-00-00"}),
        }

    def __init__(self, *args, kind=Lead.Kind.ORDER, **kwargs):
        super().__init__(*args, **kwargs)
        self.kind = kind
        if kind == Lead.Kind.SELL:
            self.fields["item"].label = "Что хотите продать"
            self.fields["item"].widget.attrs["placeholder"] = "бренд, модель, год"
            self.fields["budget"].label = "Желаемая цена, ₽"
            self.fields["comment"].label = "Состояние и комплект"
            self.fields["comment"].widget.attrs["placeholder"] = "дефекты, бирки, пыльник, чек"
        else:
            self.fields["item"].label = "Что ищете"
            self.fields["budget"].label = "Бюджет, ₽"
        self.fields["photo"].label = "Фото (необязательно)"
        self.fields["photo"].widget.attrs["accept"] = "image/*"

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if photo and photo.size > 10 * 1024 * 1024:
            raise forms.ValidationError("Фото больше 10 МБ — сожмите или пришлите консультанту")
        return photo

    def save(self, commit=True):
        lead = super().save(commit=False)
        lead.kind = self.kind
        if commit:
            lead.save()
        return lead
