from django import forms
from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["full_name", "email", "phone", "delivery_city", "delivery_address", "notes"]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "Email address"}),
            "phone": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "6912345678",
                    "min": "1000000",
                }
            ),
            "delivery_city": forms.TextInput(attrs={"class": "form-control", "placeholder": "City"}),
            "delivery_address": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Street address or showroom pickup location"}
            ),
            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Optional notes (max 500 characters)",
                }
            ),
        }