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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure server-side validation errors display Bootstrap's .invalid-feedback without JS
        if self.is_bound:
            for field_name in self.errors:
                if field_name in self.fields:
                    existing_classes = self.fields[field_name].widget.attrs.get("class", "")
                    self.fields[field_name].widget.attrs["class"] = f"{existing_classes} is-invalid".strip()