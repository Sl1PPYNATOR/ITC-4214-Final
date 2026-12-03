from django.contrib import admin

from .models import Brand, Car, CarView, Category, Country, SearchLog

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")
    ordering = ("name",)

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "slug")
    list_filter = ("country",)
    search_fields = ("name", "country__name")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "slug")
    prepopulated_fields = {"slug": ("name",)}
    list_filter = ("parent",)
    search_fields = ("name",)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "parent":
            kwargs["queryset"] = Category.objects.filter(
                parent__isnull=True
            ).exclude(slug="other")
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "brand",
        "model_name",
        "year",
        "category",
        "horsepower",
        "price",
        "fuel_type",
        "is_available",
    )
    readonly_fields = ("title",)
    list_filter = ("is_available", "brand", "category", "fuel_type", "transmission")
    search_fields = ("title", "model_name", "brand__name", "description")


@admin.register(CarView)
class CarViewAdmin(admin.ModelAdmin):
    list_display = ("car", "user", "viewed_at")
    list_filter = ("viewed_at",)


@admin.register(SearchLog)
class SearchLogAdmin(admin.ModelAdmin):
    list_display = ("query", "brand_filter", "user", "searched_at")
    list_filter = ("searched_at",)