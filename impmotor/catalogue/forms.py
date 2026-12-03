from django import forms
from django.utils.text import slugify

from .models import Brand, Car, Category, Country


class SubcategoryChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.name

class CarForm(forms.ModelForm):
    parent_category = forms.ModelChoiceField(
        queryset=Category.objects.filter(parent__isnull=True),
        required=True,
        label="Vehicle Type",
        empty_label="- Select a vehicle type -",
    )
    category = SubcategoryChoiceField(
        queryset=Category.objects.filter(parent__isnull=False).select_related("parent"),
        required=False,
        label="Subcategory",
        empty_label="- Select a subcategory -",
    )

    class Meta:
        model = Car
        fields = [
            "brand",
            "parent_category",
            "category",
            "model_name",
            "year",
            "price",
            "horsepower",
            "engine_displacement",
            "engine_type",
            "fuel_type",
            "transmission",
            "color",
            "mileage",
            "description",
            "image",
            "is_available",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        other_cat = Category.objects.filter(slug="other", parent__isnull=True).first()

        if self.instance and self.instance.pk and self.instance.category_id:
            if other_cat and self.instance.category_id == other_cat.pk:
                self.fields["parent_category"].initial = other_cat
            elif self.instance.category.parent:
                self.fields["parent_category"].initial = self.instance.category.parent

        parent_id = self.data.get("parent_category") or self.initial.get("parent_category")
        if parent_id:
            try:
                parent_obj = Category.objects.filter(pk=int(parent_id)).first()
                if parent_obj and parent_obj.slug == "other":
                    self.fields["category"].queryset = Category.objects.filter(pk=parent_obj.pk)
                elif parent_obj:
                    self.fields["category"].queryset = Category.objects.filter(
                        parent_id=parent_obj.pk
                    )
            except (ValueError, TypeError):
                pass

        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({"class": "form-check-input"})
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.update({"class": "form-select"})
            else:
                field.widget.attrs.update({"class": "form-control"})

    def clean(self):
        cleaned_data = super().clean()
        parent = cleaned_data.get("parent_category")
        subcat = cleaned_data.get("category")

        if parent and parent.slug == "other":
            cleaned_data["category"] = parent
        elif parent and not subcat:
            self.add_error("category", "Please select a subcategory for this vehicle type.")

        return cleaned_data

class BrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = ["name", "country"]  # include any other fields you use on Brand

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["country"].empty_label = "- Select a country -"
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({"class": "form-check-input"})
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.update({"class": "form-select"})
            else:
                field.widget.attrs.update({"class": "form-control"})

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            base_slug = slugify(instance.name) or "brand"
            slug = base_slug
            counter = 2
            while Brand.objects.filter(slug=slug).exclude(pk=instance.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            instance.slug = slug
        if commit:
            instance.save()
        return instance


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "parent"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["parent"].queryset = Category.objects.filter(parent__isnull=True).exclude(slug="other")
        self.fields["parent"].empty_label = "- None (Top-level category) -"
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs.update({"class": "form-select"})
            else:
                field.widget.attrs.update({"class": "form-control"})

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            base_slug = slugify(instance.name) or "category"
            slug = base_slug
            counter = 2
            while Category.objects.filter(slug=slug).exclude(pk=instance.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            instance.slug = slug
        if commit:
            instance.save()
        return instance

class CountryForm(forms.ModelForm):
    class Meta:
        model = Country
        fields = ["name", "code"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["code"].widget.attrs.update({"placeholder": "e.g., DE, IT, JP"})
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control"})