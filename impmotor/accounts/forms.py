from django import forms
from django.contrib.auth.forms import PasswordChangeForm, UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from .models import BIO_MAX_LENGTH, CITY_MAX_LENGTH, PHONE_MAX_VALUE, PHONE_MIN_VALUE, UserProfile

EMAIL_MAX_LENGTH = 254


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        max_length=EMAIL_MAX_LENGTH,
        widget=forms.EmailInput(attrs={"maxlength": EMAIL_MAX_LENGTH}),
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control"})


class UserEmailForm(forms.ModelForm):
    email = forms.EmailField(
        required=True,
        max_length=EMAIL_MAX_LENGTH,
        widget=forms.EmailInput(attrs={"maxlength": EMAIL_MAX_LENGTH}),
    )

    class Meta:
        model = User
        fields = ["email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update({"class": "form-control"})

class StyledPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            css_classes = field.widget.attrs.get("class", "")
            if "form-control" not in css_classes.split():
                css_classes = f"{css_classes} form-control".strip()
            if self.is_bound and self.errors.get(field_name):
                if "is-invalid" not in css_classes.split():
                    css_classes = f"{css_classes} is-invalid".strip()
            field.widget.attrs["class"] = css_classes
            
class ProfileUpdateForm(forms.ModelForm):
    phone = forms.IntegerField(
        required=False,
        min_value=PHONE_MIN_VALUE,
        max_value=PHONE_MAX_VALUE,
        validators=[
            MinValueValidator(
                PHONE_MIN_VALUE,
                message="Enter a valid phone number (at least 7 digits).",
            ),
            MaxValueValidator(
                PHONE_MAX_VALUE,
                message="Enter a valid phone number (at most 15 digits).",
            ),
        ],
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "placeholder": "6912345678",
                "min": str(PHONE_MIN_VALUE),
                "max": str(PHONE_MAX_VALUE),
            }
        ),
    )
    city = forms.CharField(
        required=False,
        max_length=CITY_MAX_LENGTH,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "City",
                "maxlength": str(CITY_MAX_LENGTH),
            }
        ),
    )
    bio = forms.CharField(
        required=False,
        max_length=BIO_MAX_LENGTH,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 3,
                "maxlength": str(BIO_MAX_LENGTH),
            }
        ),
    )
    

    class Meta:
        model = UserProfile
        fields = ["phone", "city", "bio"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            existing_classes = field.widget.attrs.get("class", "")
            if "form-control" not in existing_classes.split():
                field.widget.attrs["class"] = f"{existing_classes} form-control".strip()

    