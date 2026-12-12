from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


PHONE_MIN_VALUE = 1000000
PHONE_MAX_VALUE = 999999999999999
CITY_MAX_LENGTH = 80
BIO_MAX_LENGTH = 300


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("registered", "Registered User"),
        ("employee", "Employee (Local Admin)"),
        ("superuser", "Superuser Admin"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="registered",
    )
    phone = models.BigIntegerField(
        blank=True,
        null=True,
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
    )
    city = models.CharField(max_length=CITY_MAX_LENGTH, blank=True)
    bio = models.TextField(max_length=BIO_MAX_LENGTH, blank=True)

    def save(self, *args, **kwargs):
        if self.user.is_superuser:
            self.role = "superuser"
            if not self.user.is_staff:
                self.user.is_staff = True
                self.user.save(update_fields=["is_staff"])
        elif self.role == "employee":
            if not self.user.is_staff:
                self.user.is_staff = True
                self.user.save(update_fields=["is_staff"])
        elif self.role == "registered" and self.user.is_staff:
            self.user.is_staff = False
            self.user.save(update_fields=["is_staff"])
        elif self.user.is_staff and self.role != "employee":
            self.role = "employee"

        super().save(*args, **kwargs)

    @property
    def is_local_admin(self):
        return self.role in ("employee", "superuser") or self.user.is_staff

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        if instance.is_superuser:
            role = "superuser"
        elif instance.is_staff:
            role = "employee"
        else:
            role = "registered"
        UserProfile.objects.create(user=instance, role=role)