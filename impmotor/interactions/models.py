from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from catalogue.models import Car


class WishlistItem(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wishlist_items",
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name="wishlisted_by",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "car")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} saved {self.car}"


class CarReview(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="car_reviews",
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(max_length=600, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "car")
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.user.username} - {self.car} ({self.rating}/5)"