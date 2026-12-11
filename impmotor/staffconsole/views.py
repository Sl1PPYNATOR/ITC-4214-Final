from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from home.models import ContactMessage
from interactions.models import CarReview, WishlistItem
from orders.models import Order
from functools import wraps



from catalogue.models import Brand, Car, CarView, Category, Country, SearchLog
from .forms import (
    BrandForm,
    CarForm,
    CategoryForm,
    CountryForm,
    StaffUserCreateForm,
    StaffUserUpdateForm,
)

User = get_user_model()

def staff_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not is_staff_user(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return _wrapped

def is_staff_user(user):
    return user.is_authenticated and user.is_staff


def _get_category_map():
    subcategories = Category.objects.filter(parent__isnull=False).values("id", "name", "parent_id")
    mapping = {}
    for sub in subcategories:
        mapping.setdefault(str(sub["parent_id"]), []).append({"id": sub["id"], "name": sub["name"]})
    return mapping


def _get_other_category_id():
    other_cat = Category.objects.filter(slug="other", parent__isnull=True).first()
    return str(other_cat.pk) if other_cat else ""


# --- VEHICLES ---


@staff_required
def vehicle_list(request):
    vehicles = Car.objects.select_related("brand", "category", "category__parent").order_by("-created_at", "title")
    return render(request, "staffconsole/vehicle_list.html", {"active_tab": "vehicles", "vehicles": vehicles})


@staff_required
def vehicle_create(request):
    if request.method == "POST":
        form = CarForm(request.POST, request.FILES)
        if form.is_valid():
            car = form.save()
            messages.success(request, f'Vehicle "{car.title}" was added.')
            if "_addanother" in request.POST:
                return redirect("staffconsole:vehicle_create")
            return redirect("staffconsole:vehicle_list")
    else:
        form = CarForm()

    return render(
        request,
        "staffconsole/car_form.html",
        {
            "active_tab": "vehicles",
            "form": form,
            "page_title": "Add Vehicle",
            "submit_label": "Save",
            "show_add_another": True,
            "cancel_url": "staffconsole:vehicle_list",
            "category_map": _get_category_map(),
            "other_category_id": _get_other_category_id(),
        },
    )


@staff_required
def vehicle_update(request, pk):
    car = get_object_or_404(Car, pk=pk)
    if request.method == "POST":
        form = CarForm(request.POST, request.FILES, instance=car)
        if form.is_valid():
            form.save()
            messages.success(request, f'Vehicle "{car.title}" was updated.')
            return redirect("staffconsole:vehicle_list")
    else:
        form = CarForm(instance=car)

    return render(
        request,
        "staffconsole/car_form.html",
        {
            "active_tab": "vehicles",
            "form": form,
            "car": car,
            "page_title": f"Edit {car.title}",
            "submit_label": "Update Vehicle",
            "cancel_url": "staffconsole:vehicle_list",
            "delete_url": "staffconsole:vehicle_delete",
            "category_map": _get_category_map(),
            "other_category_id": _get_other_category_id(),
        },
    )


@staff_required
def vehicle_delete(request, pk):
    car = get_object_or_404(Car, pk=pk)
    if request.method == "POST":
        title = car.title
        car.delete()
        messages.success(request, f'Vehicle "{title}" was deleted.')
        return redirect("staffconsole:vehicle_list")

    return render(
        request,
        "staffconsole/confirm_delete.html",
        {
            "active_tab": "vehicles",
            "object": car,
            "object_type": "Vehicle",
            "cancel_url": "staffconsole:vehicle_list",
        },
    )


# --- BRANDS ---


@staff_required
def brand_list(request):
    brands = Brand.objects.select_related("country").annotate(car_count=Count("cars")).order_by("name")
    return render(request, "staffconsole/brand_list.html", {"active_tab": "brands", "brands": brands})


@staff_required
def brand_create(request):
    if request.method == "POST":
        form = BrandForm(request.POST)
        if form.is_valid():
            brand = form.save()
            messages.success(request, f'Brand "{brand.name}" was added.')
            if "_addanother" in request.POST:
                return redirect("staffconsole:brand_create")
            return redirect("staffconsole:brand_list")
    else:
        form = BrandForm()

    return render(
        request,
        "staffconsole/generic_form.html",
        {
            "active_tab": "brands",
            "form": form,
            "page_title": "Add Brand",
            "submit_label": "Save",
            "show_add_another": True,
            "cancel_url": "staffconsole:brand_list",
        },
    )


@staff_required
def brand_update(request, pk):
    brand = get_object_or_404(Brand, pk=pk)
    if request.method == "POST":
        form = BrandForm(request.POST, instance=brand)
        if form.is_valid():
            form.save()
            messages.success(request, f'Brand "{brand.name}" was updated.')
            return redirect("staffconsole:brand_list")
    else:
        form = BrandForm(instance=brand)

    return render(
        request,
        "staffconsole/generic_form.html",
        {
            "active_tab": "brands",
            "form": form,
            "object": brand,
            "page_title": f"Edit {brand.name}",
            "submit_label": "Update Brand",
            "cancel_url": "staffconsole:brand_list",
            "delete_url": "staffconsole:brand_delete",
        },
    )


@staff_required
def brand_delete(request, pk):
    brand = get_object_or_404(Brand, pk=pk)
    if request.method == "POST":
        name = brand.name
        brand.delete()
        messages.success(request, f'Brand "{name}" was deleted.')
        return redirect("staffconsole:brand_list")

    return render(
        request,
        "staffconsole/confirm_delete.html",
        {"active_tab": "brands", "object": brand, "object_type": "Brand", "cancel_url": "staffconsole:brand_list"},
    )


# --- CATEGORIES ---


@staff_required
def category_list(request):
    categories = Category.objects.select_related("parent").annotate(car_count=Count("cars")).order_by("parent__name", "name")
    return render(request, "staffconsole/category_list.html", {"active_tab": "categories", "categories": categories})


@staff_required
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, f'Category "{category}" was added.')
            if "_addanother" in request.POST:
                return redirect("staffconsole:category_create")
            return redirect("staffconsole:category_list")
    else:
        form = CategoryForm()

    return render(
        request,
        "staffconsole/generic_form.html",
        {
            "active_tab": "categories",
            "form": form,
            "page_title": "Add Category",
            "submit_label": "Save",
            "show_add_another": True,
            "cancel_url": "staffconsole:category_list",
        },
    )


@staff_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f'Category "{category}" was updated.')
            return redirect("staffconsole:category_list")
    else:
        form = CategoryForm(instance=category)

    return render(
        request,
        "staffconsole/generic_form.html",
        {
            "active_tab": "categories",
            "form": form,
            "object": category,
            "page_title": f"Edit {category}",
            "submit_label": "Update Category",
            "cancel_url": "staffconsole:category_list",
            "delete_url": "staffconsole:category_delete",
        },
    )


@staff_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        name = str(category)
        category.delete()
        messages.success(request, f'Category "{name}" was deleted.')
        return redirect("staffconsole:category_list")

    return render(
        request,
        "staffconsole/confirm_delete.html",
        {"active_tab": "categories", "object": category, "object_type": "Category", "cancel_url": "staffconsole:category_list"},
    )


# --- COUNTRIES ---


@staff_required
def country_list(request):
    countries = Country.objects.annotate(brand_count=Count("brands")).order_by("name")
    return render(request, "staffconsole/country_list.html", {"active_tab": "countries", "countries": countries})


@staff_required
def country_create(request):
    if request.method == "POST":
        form = CountryForm(request.POST)
        if form.is_valid():
            country = form.save()
            messages.success(request, f'Country "{country.name}" was added.')
            if "_addanother" in request.POST:
                return redirect("staffconsole:country_create")
            return redirect("staffconsole:country_list")
    else:
        form = CountryForm()

    return render(
        request,
        "staffconsole/generic_form.html",
        {
            "active_tab": "countries",
            "form": form,
            "page_title": "Add Country",
            "submit_label": "Save",
            "show_add_another": True,
            "cancel_url": "staffconsole:country_list",
        },
    )


@staff_required
def country_update(request, pk):
    country = get_object_or_404(Country, pk=pk)
    if request.method == "POST":
        form = CountryForm(request.POST, instance=country)
        if form.is_valid():
            form.save()
            messages.success(request, f'Country "{country.name}" was updated.')
            return redirect("staffconsole:country_list")
    else:
        form = CountryForm(instance=country)

    return render(
        request,
        "staffconsole/generic_form.html",
        {
            "active_tab": "countries",
            "form": form,
            "object": country,
            "page_title": f"Edit {country.name}",
            "submit_label": "Update Country",
            "cancel_url": "staffconsole:country_list",
            "delete_url": "staffconsole:country_delete",
        },
    )


@staff_required
def country_delete(request, pk):
    country = get_object_or_404(Country, pk=pk)
    if request.method == "POST":
        name = country.name
        country.delete()
        messages.success(request, f'Country "{name}" was deleted.')
        return redirect("staffconsole:country_list")

    return render(
        request,
        "staffconsole/confirm_delete.html",
        {"active_tab": "countries", "object": country, "object_type": "Country", "cancel_url": "staffconsole:country_list"},
    )


# --- USERS ---


@staff_required
def user_list(request):
    users = User.objects.order_by("-date_joined")
    return render(request, "staffconsole/user_list.html", {"active_tab": "users", "users": users})


@staff_required
def user_create(request):
    if request.method == "POST":
        form = StaffUserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User "{user.username}" was created.')
            if "_addanother" in request.POST:
                return redirect("staffconsole:user_create")
            return redirect("staffconsole:user_list")
    else:
        form = StaffUserCreateForm()

    return render(
        request,
        "staffconsole/generic_form.html",
        {
            "active_tab": "users",
            "form": form,
            "page_title": "Add User",
            "submit_label": "Save",
            "show_add_another": True,
            "cancel_url": "staffconsole:user_list",
        },
    )


@staff_required
def user_update(request, pk):
    target_user = get_object_or_404(User, pk=pk)
    if target_user.is_superuser and not request.user.is_superuser:
        raise PermissionDenied
    if request.method == "POST":
        form = StaffUserUpdateForm(request.POST, instance=target_user, current_user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f'User "{target_user.username}" was updated.')
            return redirect("staffconsole:user_list")
    else:
        form = StaffUserUpdateForm(instance=target_user, current_user=request.user)

    return render(
        request,
        "staffconsole/generic_form.html",
        {
            "active_tab": "users",
            "form": form,
            "object": target_user,
            "page_title": f"Edit User: {target_user.username}",
            "submit_label": "Update User",
            "cancel_url": "staffconsole:user_list",
            "delete_url": None if target_user == request.user else "staffconsole:user_delete",
        },
    )


@staff_required
def user_delete(request, pk):
    target_user = get_object_or_404(User, pk=pk)
    if target_user == request.user:
        messages.error(request, "You cannot delete your own account while logged in.")
        return redirect("staffconsole:user_list")

    if request.method == "POST":
        username = target_user.username
        target_user.delete()
        messages.success(request, f'User "{username}" was deleted.')
        return redirect("staffconsole:user_list")

    return render(
        request,
        "staffconsole/confirm_delete.html",
        {"active_tab": "users", "object": target_user, "object_type": "User", "cancel_url": "staffconsole:user_list"},
    )


# --- ANALYTICS ---


@staff_required
def analytics_dashboard(request):
    top_viewed = (
        Car.objects.annotate(view_count=Count("views"))
        .select_related("brand")
        .order_by("-view_count", "title")[:5]
    )
    recent_searches = SearchLog.objects.all()[:10]
    context = {
        "active_tab": "analytics",
        "total_cars": Car.objects.count(),
        "available_cars": Car.objects.filter(is_available=True).count(),
        "total_views": CarView.objects.count(),
        "top_viewed": top_viewed,
        "recent_searches": recent_searches,
    }
    return render(request, "staffconsole/analytics_dashboard.html", context)


@staff_required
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

# --- CONTACT MESSAGES ---


@staff_required
def message_list(request):
    status = request.GET.get("status", "all")
    qs = ContactMessage.objects.select_related("user")

    if status == "unread":
        qs = qs.filter(is_read=False)
    elif status == "read":
        qs = qs.filter(is_read=True)

    return render(
        request,
        "staffconsole/message_list.html",
        {
            "active_tab": "messages",
            "inquiries": qs,
            "status_filter": status,
            "unread_count": ContactMessage.objects.filter(is_read=False).count(),
        },
    )


@staff_required
def message_toggle_read(request, pk):
    if request.method == "POST":
        inquiry = get_object_or_404(ContactMessage, pk=pk)
        inquiry.is_read = not inquiry.is_read
        inquiry.save(update_fields=["is_read"])
        state_label = "read" if inquiry.is_read else "unread"
        messages.success(request, f'Marked message from "{inquiry.name}" as {state_label}.')
    return redirect("staffconsole:message_list")


@staff_required
def message_delete(request, pk):
    inquiry = get_object_or_404(ContactMessage, pk=pk)
    if request.method == "POST":
        inquiry.delete()
        messages.success(request, "Contact message deleted.")
        return redirect("staffconsole:message_list")
    return render(
        request,
        "staffconsole/confirm_delete.html",
        {
            "active_tab": "messages",
            "object": inquiry,
            "page_title": f"Delete Message: {inquiry.subject}",
            "cancel_url": "staffconsole:message_list",
        },
    )

@staff_required
def message_detail(request, pk):
    inquiry = get_object_or_404(ContactMessage.objects.select_related("user"), pk=pk)
    if not inquiry.is_read:
        inquiry.is_read = True
        inquiry.save(update_fields=["is_read"])

    return render(
        request,
        "staffconsole/message_detail.html",
        {
            "active_tab": "messages",
            "inquiry": inquiry,
        },
    )

# --- REVIEWS & WISHLISTS (VIEW & DELETE ONLY) ---


@staff_required
def review_list(request):
    reviews = CarReview.objects.select_related("user", "car", "car__brand").all()
    rating_filter = request.GET.get("rating", "").strip()
    if rating_filter.isdigit():
        reviews = reviews.filter(rating=int(rating_filter))

    return render(
        request,
        "staffconsole/review_list.html",
        {
            "active_tab": "reviews",
            "reviews": reviews,
            "selected_rating": rating_filter,
        },
    )


@staff_required
def review_delete(request, pk):
    review = get_object_or_404(CarReview, pk=pk)
    if request.method == "POST":
        label = f"{review.user.username}'s review on {review.car.title}"
        review.delete()
        messages.success(request, f'Deleted {label}.')
        return redirect("staffconsole:review_list")

    return render(
        request,
        "staffconsole/confirm_delete.html",
        {
            "active_tab": "reviews",
            "object": review,
            "object_type": "Review",
            "cancel_url": "staffconsole:review_list",
        },
    )

@staff_required
def review_detail(request, pk):
    review = get_object_or_404(
        CarReview.objects.select_related("user", "car", "car__brand"),
        pk=pk,
    )
    return render(
        request,
        "staffconsole/review_detail.html",
        {
            "active_tab": "reviews",
            "review": review,
        },
    )


@staff_required
def wishlist_list(request):
    wishlist_items = WishlistItem.objects.select_related("user", "car", "car__brand").all()
    return render(
        request,
        "staffconsole/wishlist_list.html",
        {
            "active_tab": "wishlists",
            "wishlist_items": wishlist_items,
        },
    )


@staff_required
def wishlist_delete(request, pk):
    item = get_object_or_404(WishlistItem, pk=pk)
    if request.method == "POST":
        label = f"{item.user.username}'s wishlist item for {item.car.title}"
        item.delete()
        messages.success(request, f'Removed {label}.')
        return redirect("staffconsole:wishlist_list")

    return render(
        request,
        "staffconsole/confirm_delete.html",
        {
            "active_tab": "wishlists",
            "object": item,
            "object_type": "Wishlist Item",
            "cancel_url": "staffconsole:wishlist_list",
        },
    )

# --- ORDERS ---


@staff_required
def order_list(request):
    status = request.GET.get("status", "all").strip()
    orders = (
        Order.objects.select_related("user")
        .prefetch_related("items", "items__car", "items__car__brand")
        .order_by("-created_at")
    )
    valid_statuses = {code for code, _ in Order.STATUS_CHOICES}
    if status in valid_statuses:
        orders = orders.filter(status=status)
    else:
        status = "all"

    return render(
        request,
        "staffconsole/order_list.html",
        {
            "active_tab": "orders",
            "orders": orders,
            "status_filter": status,
            "status_choices": Order.STATUS_CHOICES,
        },
    )


@staff_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related("user").prefetch_related(
            "items", "items__car", "items__car__brand", "items__car__category"
        ),
        pk=pk,
    )
    valid_statuses = {code for code, _ in Order.STATUS_CHOICES}

    if request.method == "POST":
        new_status = request.POST.get("status", "").strip()
        if new_status in valid_statuses:
            with transaction.atomic():
                order.status = new_status
                order.save(update_fields=["status", "updated_at"])
                order.recalculate_total()
                order.sync_car_availability()
            messages.success(
                request,
                f"Order #{order.pk} status updated to {order.get_status_display()}.",
            )
            return redirect("staffconsole:order_detail", pk=order.pk)
        messages.error(request, "Invalid order status selected.")

    return render(
        request,
        "staffconsole/order_detail.html",
        {
            "active_tab": "orders",
            "order": order,
            "status_choices": Order.STATUS_CHOICES,
        },
    )

@staff_required
def order_delete(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        order_label = f"Order #{order.pk}"
        with transaction.atomic():
            order.status = "cancelled"
            order.sync_car_availability()
            order.delete()
        messages.success(request, f"{order_label} has been permanently deleted.")
        return redirect("staffconsole:order_list")

    return render(
        request,
        "staffconsole/confirm_delete.html",
        {
            "object": f"Order #{order.pk} ({order.user.username})",
            "object_type": "Order",
            "cancel_url": "staffconsole:order_list",
        },
    )