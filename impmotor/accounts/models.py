from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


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
    phone = models.CharField(max_length=25, blank=True)
    city = models.CharField(max_length=80, blank=True)
    bio = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        # Keep role and Django's built-in staff/superuser flags aligned
        if self.user.is_superuser:
            self.role = "superuser"
        elif self.user.is_staff or self.role == "employee":
            self.role = "employee"
            if not self.user.is_staff:
                self.user.is_staff = True
                self.user.save(update_fields=["is_staff"])
        else:
            self.role = "registered"
        super().save(*args, **kwargs)

    @property
    def is_local_admin(self):
        return self.role in ("employee", "superuser") or self.user.is_staff

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_user_profile(_sender, instance, created, **kwargs):
    if created:
        if instance.is_superuser:
            role = "superuser"
        elif instance.is_staff:
            role = "employee"
        else:
            role = "registered"
        UserProfile.objects.create(user=instance, role=role)
    elif hasattr(instance, "profile"):
        instance.profile.save()