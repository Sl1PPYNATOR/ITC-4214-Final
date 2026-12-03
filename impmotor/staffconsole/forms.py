from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from catalogue.forms import BrandForm, CarForm, CategoryForm, CountryForm

User = get_user_model()


class StaffUserCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name", "is_staff", "is_active"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if getattr(field.widget, "input_type", "") == "checkbox":
                field.widget.attrs.update({"class": "form-check-input"})
            else:
                field.widget.attrs.update({"class": "form-control"})


class StaffUserUpdateForm(forms.ModelForm):
    new_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        help_text="Leave blank to keep the user's current password.",
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "is_staff",
            "is_superuser",
            "is_active",
        ]

    def __init__(self, *args, current_user=None, **kwargs):
        self.current_user = current_user
        super().__init__(*args, **kwargs)

        can_edit_superuser = bool(current_user and current_user.is_superuser)
        if not can_edit_superuser and "is_superuser" in self.fields:
            del self.fields["is_superuser"]

        for field in self.fields.values():
            if getattr(field.widget, "input_type", "") == "checkbox":
                field.widget.attrs.update({"class": "form-check-input"})
            else:
                field.widget.attrs.update({"class": "form-control"})

    def clean_is_superuser(self):
        can_edit_superuser = bool(self.current_user and self.current_user.is_superuser)
        if not can_edit_superuser:
            return self.instance.pk and self.instance.is_superuser
        return self.cleaned_data.get("is_superuser", False)

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("new_password")
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user