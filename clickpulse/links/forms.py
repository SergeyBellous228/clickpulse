from django import forms
from .models import ShortLink

class ShortLinkForm(forms.ModelForm):
    utm_source = forms.CharField(max_length=100, required=False, label="UTM Source")
    utm_medium = forms.CharField(max_length=100, required=False, label="UTM Medium")
    utm_campaign = forms.CharField(max_length=100, required=False, label="UTM Campaign")

    class Meta:
        model = ShortLink
        fields = [
            "slug",
            "base_url",
            "brand_color",
            "max_clicks",
            "cost_per_click",
        ]
        widgets = {
            "brand_color": forms.ColorInput
        }

    def clean(self):
        cleaned_data = super().clean()
        utm_medium = cleaned_data.get("utm_medium")
        utm_campaign = cleaned_data.get("utm_campaign")
        cost_per_click = cleaned_data.get("cost_per_click")

        if utm_medium == "cpc":
            if not utm_campaign:
                self.add_error("utm_campaign", "Для utm_medium='cpc' обов'язково вкажіть utm_campaign.")
            if cost_per_click is None or cost_per_click <= 0:
                self.add_error("cost_per_click", "Для utm_medium='cpc' ціна за клік має бути більшою за 0.")

        return cleaned_data


