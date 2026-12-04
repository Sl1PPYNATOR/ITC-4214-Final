from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "contactName",
                    "maxlength": "50",
                    "placeholder": "Max length: 50 Characters",
                    "required": True,
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "id": "contactEmail",
                    "maxlength": "50",
                    "placeholder": "Max length: 50 Characters (name@example.com)",
                    "required": True,
                }
            ),
            "subject": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "contactSubject",
                    "maxlength": "75",
                    "placeholder": "Max length: 75 Characters",
                    "required": True,
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "id": "contactMessage",
                    "rows": 4,
                    "maxlength": "650",
                    "placeholder": "Max length: 650 Characters",
                    "required": True,
                }
            ),
        }