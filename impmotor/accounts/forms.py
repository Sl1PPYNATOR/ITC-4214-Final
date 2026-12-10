from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from .models import UserProfile

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control"})


class UserEmailForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update({"class": "form-control"})


class ProfileUpdateForm(forms.ModelForm):
    phone = forms.IntegerField(
        required=False,
        validators=[
            MinValueValidator(
                1000000,
                message="Enter a valid phone number (at least 7 digits).",
            )
        ],
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "placeholder": "6912345678",
                "min": "1000000",
            }
        ),
    )

    class Meta:
        model = UserProfile
        fields = ["phone", "city", "bio"]
        widgets = {
            "city": forms.TextInput(attrs={"class": "form-control", "placeholder": "City"}),
            "bio": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "maxlength": 300,
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            existing_classes = field.widget.attrs.get("class", "")
            if "form-control" not in existing_classes.split():
                field.widget.attrs["class"] = f"{existing_classes} form-control".strip()