from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BrandForm, CarForm, CategoryForm
from .models import Brand, Car, CarView, Category, SearchLog


def is_staff_user(user):
    return user.is_authenticated and user.is_staff


def car_list(request):
    cars = Car.objects.select_related("brand", "category").all()

    query = request.GET.get("q", "").strip()
    brand_slug = request.GET.get("brand", "").strip()
    category_slug = request.GET.get("category", "").strip()
    fuel = request.GET.get("fuel", "").strip()
    available_only = request.GET.get("available", "").strip()

    if query:
        cars = cars.filter(
            Q(title__icontains=query)
            | Q(model_name__icontains=query)
            | Q(brand__name__icontains=query)
            | Q(description__icontains=query)
        )
    if brand_slug:
        cars = cars.filter(brand__slug=brand_slug)
    if category_slug:
        cars = cars.filter(
            Q(category__slug=category_slug) | Q(category__parent__slug=category_slug)
        )
    if fuel:
        cars = cars.filter(fuel_type=fuel)
    if available_only == "1":
        cars = cars.filter(is_available=True)

    if query or brand_slug:
        SearchLog.objects.create(
            user=request.user if request.user.is_authenticated else None,
            query=query[:120],
            brand_filter=brand_slug[:80],
        )

    return render(
        request,
        "catalogue/car_list.html",
        {
            "cars": cars,
            "brands": Brand.objects.all(),
            "categories": Category.objects.select_related("parent").all(),
            "fuel_choices": Car.FUEL_CHOICES,
            "query": query,
            "selected_brand": brand_slug,
            "selected_category": category_slug,
            "selected_fuel": fuel,
            "available_only": available_only,
        },
    )


def car_detail(request, pk):
    car = get_object_or_404(Car.objects.select_related("brand", "category"), pk=pk)
    CarView.objects.create(
        car=car,
        user=request.user if request.user.is_authenticated else None,
    )
    return render(request, "catalogue/car_detail.html", {"car": car})

def _get_category_map():
    subcategories = Category.objects.filter(parent__isnull=False).values(
        "id", "name", "parent_id"
    )
    mapping = {}
    for sub in subcategories:
        mapping.setdefault(str(sub["parent_id"]), []).append(
            {"id": sub["id"], "name": sub["name"]}
        )
    return mapping


def _get_other_category_id():
    other_cat = Category.objects.filter(slug="other", parent__isnull=True).first()
    return str(other_cat.pk) if other_cat else ""


@user_passes_test(is_staff_user)
def car_create(request):
    if request.method == "POST":
        form = CarForm(request.POST, request.FILES)
        if form.is_valid():
            car = form.save()
            messages.success(
                request,
                f'The vehicle "{car.title}" was added successfully. You may add another vehicle below.'
                if "_addanother" in request.POST
                else f'The vehicle "{car.title}" was added successfully.',
            )
            if "_addanother" in request.POST:
                return redirect("catalogue:car_create")
            return redirect("catalogue:car_detail", pk=car.pk)
    else:
        form = CarForm()

    return render(
        request,
        "catalogue/car_form.html",
        {
            "form": form,
            "page_title": "Add Vehicle",
            "submit_label": "Save",
            "show_add_another": True,
            "category_map": _get_category_map(),
            "other_category_id": _get_other_category_id(),
        },
    )


@user_passes_test(is_staff_user)
def car_update(request, pk):
    car = get_object_or_404(Car, pk=pk)
    if request.method == "POST":
        form = CarForm(request.POST, request.FILES, instance=car)
        if form.is_valid():
            form.save()
            messages.success(request, f"{car.title} has been updated.")
            return redirect("catalogue:car_detail", pk=car.pk)
    else:
        form = CarForm(instance=car)

    return render(
        request,
        "catalogue/car_form.html",
        {
            "form": form,
            "car": car,
            "page_title": f"Edit {car.title}",
            "submit_label": "Update Vehicle",
            "category_map": _get_category_map(),
            "other_category_id": _get_other_category_id(),
        },
    )


@user_passes_test(is_staff_user)
def car_delete(request, pk):
    car = get_object_or_404(Car, pk=pk)
    if request.method == "POST":
        car_title = car.title
        car.delete()
        messages.success(request, f"{car_title} was removed from the catalogue.")
        return redirect("catalogue:car_list")

    return render(request, "catalogue/car_confirm_delete.html", {"car": car})


@user_passes_test(is_staff_user)
def analytics_dashboard(request):
    top_viewed = (
        Car.objects.annotate(view_count=Count("views"))
        .select_related("brand")
        .order_by("-view_count", "title")[:5]
    )
    recent_searches = SearchLog.objects.all()[:10]
    context = {
        "total_cars": Car.objects.count(),
        "available_cars": Car.objects.filter(is_available=True).count(),
        "total_views": CarView.objects.count(),
        "top_viewed": top_viewed,
        "recent_searches": recent_searches,
    }
    return render(request, "catalogue/analytics_dashboard.html", context)


@user_passes_test(is_staff_user)
def analytics_data_api(request):
    by_brand = list(
        Brand.objects.annotate(car_count=Count("cars"))
        .values("name", "car_count")
        .order_by("-car_count", "name")
    )
    by_fuel = list(
        Car.objects.values("fuel_type")
        .annotate(count=Count("id"))
        .order_by("-count")
    )
    return JsonResponse({"by_brand": by_brand, "by_fuel": by_fuel})

@user_passes_test(is_staff_user)
def brand_create(request):
    if request.method == "POST":
        form = BrandForm(request.POST)
        if form.is_valid():
            brand = form.save()
            messages.success(
                request,
                f'The brand "{brand.name}" was added successfully. You may add another brand below.'
                if "_addanother" in request.POST
                else f'The brand "{brand.name}" was added successfully.',
            )
            if "_addanother" in request.POST:
                return redirect("catalogue:brand_create")
            return redirect("catalogue:car_create")
    else:
        form = BrandForm()

    return render(
        request,
        "catalogue/taxonomy_form.html",
        {
            "form": form,
            "page_title": "Add Brand",
            "submit_label": "Save",
            "show_add_another": True,
        },
    )


@user_passes_test(is_staff_user)
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(
                request,
                f'The category "{category}" was added successfully. You may add another category below.'
                if "_addanother" in request.POST
                else f'The category "{category}" was added successfully.',
            )
            if "_addanother" in request.POST:
                return redirect("catalogue:category_create")
            return redirect("catalogue:car_create")
    else:
        form = CategoryForm()

    return render(
        request,
        "catalogue/taxonomy_form.html",
        {
            "form": form,
            "page_title": "Add Category",
            "submit_label": "Save",
            "show_add_another": True,
        },
    )
