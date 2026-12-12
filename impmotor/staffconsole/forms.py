from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.password_validation import validate_password

from catalogue.forms import BrandForm, CarForm, CategoryForm, CountryForm

User = get_user_model()


class StaffUserCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "email", "is_staff", "is_active"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if getattr(field.widget, "input_type", "") == "checkbox":
                field.widget.attrs.update({"class": "form-check-input"})
            else:
                field.widget.attrs.update({"class": "form-control"})


class StaffUserUpdateForm(forms.ModelForm):
    new_password = forms.CharField(
        label="New password",
        required=False,
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "autocomplete": "new-password",
                "placeholder": "Leave blank to keep current password",
            }
        ),
        help_text="Leave blank to keep the user's current password.",
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "is_staff",
            "is_superuser",
            "is_active",
        ]

    def __init__(self, *args, current_user=None, **kwargs):
        self.current_user = current_user
        super().__init__(*args, **kwargs)

        # Prevent username and email edits in the UI for everyone
        for locked_field in ("username", "email"):
            if locked_field in self.fields:
                self.fields[locked_field].required = False
                self.fields[locked_field].disabled = True

        # Only superusers can see or grant superuser status
        can_edit_superuser = bool(current_user and current_user.is_superuser)
        if not can_edit_superuser and "is_superuser" in self.fields:
            del self.fields["is_superuser"]

        for field in self.fields.values():
            if getattr(field.widget, "input_type", "") == "checkbox":
                field.widget.attrs.update({"class": "form-check-input"})
            else:
                field.widget.attrs.update({"class": "form-control"})

    def clean_username(self):
        # Always preserve the existing username server-side
        if self.instance and self.instance.pk:
            return self.instance.username
        return self.cleaned_data.get("username")

    def clean_email(self):
        # Always preserve the existing email server-side
        if self.instance and self.instance.pk:
            return self.instance.email
        return self.cleaned_data.get("email")

    def clean_new_password(self):
        password = self.cleaned_data.get("new_password")
        if password:
            validate_password(password, user=self.instance)
        return password

    def clean_is_superuser(self):
        can_edit_superuser = bool(self.current_user and self.current_user.is_superuser)
        if not can_edit_superuser:
            return bool(self.instance and self.instance.pk and self.instance.is_superuser)
        return bool(self.cleaned_data.get("is_superuser", False))

    def save(self, commit=True):
        user = super().save(commit=False)

        # Double-check locked fields against the database record
        if self.instance and self.instance.pk:
            db_user = User.objects.get(pk=self.instance.pk)
            user.username = db_user.username
            user.email = db_user.email
            if not (self.current_user and self.current_user.is_superuser):
                user.is_superuser = db_user.is_superuser

        if user.is_superuser:
            user.is_staff = True

        password = self.cleaned_data.get("new_password")
        if password:
            user.set_password(password)

        if commit:
            user.save()
            if hasattr(user, "profile"):
                if not user.is_staff and not user.is_superuser:
                    user.profile.role = "registered"
                user.profile.save()
            self.save_m2m()

        return user