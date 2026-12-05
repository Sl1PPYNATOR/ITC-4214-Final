from django.contrib import admin
from .models import CarReview, WishlistItem


class ReadOnlyDeleteAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return True

    def has_view_permission(self, request, obj=None):
        return True


@admin.register(WishlistItem)
class WishlistItemAdmin(ReadOnlyDeleteAdmin):
    list_display = ("user", "car", "created_at")
    search_fields = ("user__username", "car__title")
    readonly_fields = ("user", "car", "created_at")


@admin.register(CarReview)
class CarReviewAdmin(ReadOnlyDeleteAdmin):
    list_display = ("user", "car", "rating", "updated_at")
    list_filter = ("rating",)
    search_fields = ("user__username", "car__title", "comment")
    readonly_fields = ("user", "car", "rating", "comment", "created_at", "updated_at")