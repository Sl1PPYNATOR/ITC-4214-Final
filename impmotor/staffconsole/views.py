from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, F, Q, Sum
from django.db.models.functions import TruncDate
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from functools import wraps
from datetime import date, timedelta

from home.models import ContactMessage
from interactions.models import CarReview, WishlistItem
from orders.models import Order, OrderItem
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
    """Restrict view access to authenticated staff users; raise 403 otherwise."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not is_staff_user(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return _wrapped


def is_staff_user(user):
    """Return True if the user is logged in and flagged as staff."""
    return user.is_authenticated and user.is_staff


def _get_category_map():
    """Build a parent_id -> [{id, name}, ...] mapping for car_form.js dynamic dropdowns."""
    subcategories = Category.objects.filter(parent__isnull=False).values("id", "name", "parent_id")
    mapping = {}
    for sub in subcategories:
        mapping.setdefault(str(sub["parent_id"]), []).append({"id": sub["id"], "name": sub["name"]})
    return mapping


def _get_other_category_id():
    """Return the primary key string for the top-level 'other' category if it exists."""
    other_cat = Category.objects.filter(slug="other", parent__isnull=True).first()
    return str(other_cat.pk) if other_cat else ""


# --- VEHICLES ---


@staff_required
def vehicle_list(request):
    """List all vehicles in the staff console."""
    vehicles = Car.objects.select_related("brand", "category", "category__parent").order_by("-created_at", "title")
    return render(request, "staffconsole/vehicle_list.html", {"active_tab": "vehicles", "vehicles": vehicles})


@staff_required
def vehicle_create(request):
    """Create a new vehicle record, optionally returning to a fresh form via _addanother."""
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
    """Update an existing vehicle's details and category assignment."""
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
    """Confirm and delete a vehicle after a POST request."""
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
    """List brands with their associated country and vehicle count."""
    brands = Brand.objects.select_related("country").annotate(car_count=Count("cars")).order_by("name")
    return render(request, "staffconsole/brand_list.html", {"active_tab": "brands", "brands": brands})


@staff_required
def brand_create(request):
    """Create a new vehicle brand."""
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
    """Edit an existing brand."""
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
    """Confirm and delete a brand."""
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
    """List vehicle categories and subcategories with assigned car counts."""
    categories = Category.objects.select_related("parent").annotate(car_count=Count("cars")).order_by("parent__name", "name")
    return render(request, "staffconsole/category_list.html", {"active_tab": "categories", "categories": categories})


@staff_required
def category_create(request):
    """Create a new category or subcategory."""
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
    """Edit an existing category."""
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
    """Confirm and delete a category."""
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
    """List countries with associated brand counts."""
    countries = Country.objects.annotate(brand_count=Count("brands")).order_by("name")
    return render(request, "staffconsole/country_list.html", {"active_tab": "countries", "countries": countries})


@staff_required
def country_create(request):
    """Create a new country record."""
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
    """Edit an existing country record."""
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
    """Confirm and delete a country record."""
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
    """List user accounts ordered by join date."""
    users = User.objects.order_by("-date_joined")
    return render(request, "staffconsole/user_list.html", {"active_tab": "users", "users": users})


@staff_required
def user_create(request):
    """Create a user account via StaffUserCreateForm."""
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
    """Update user roles/password; prevent non-superusers from editing superuser accounts."""
    target_user = get_object_or_404(User, pk=pk)
    # Privilege escalation guard: non-superusers cannot modify superuser accounts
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
            # Prevent self-deletion from the edit screen
            "delete_url": None if target_user == request.user else "staffconsole:user_delete",
        },
    )


@staff_required
def user_delete(request, pk):
    """Delete another user account after confirmation; block deleting oneself."""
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


# --- CONTACT MESSAGES ---


@staff_required
def message_list(request):
    """List contact inquiries filtered by read/unread status."""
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
    """Flip the is_read flag on a contact message via POST."""
    if request.method == "POST":
        inquiry = get_object_or_404(ContactMessage, pk=pk)
        inquiry.is_read = not inquiry.is_read
        inquiry.save(update_fields=["is_read"])
        state_label = "read" if inquiry.is_read else "unread"
        messages.success(request, f'Marked message from "{inquiry.name}" as {state_label}.')
    return redirect("staffconsole:message_list")


@staff_required
def message_delete(request, pk):
    """Confirm and delete a contact inquiry."""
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
    """View a single contact inquiry and mark it as read."""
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
    """List vehicle reviews with optional star-rating filtering."""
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
    """Confirm and delete a user review."""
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
    """Display full details for a single vehicle review."""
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
    """List user wishlist entries across vehicles."""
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
    """Confirm and remove a wishlist entry."""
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
    """List customer orders with optional status filtering."""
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
    """Inspect an order and atomically update its status, total, and car availability."""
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
            # Keep status, total recalculation, and vehicle availability consistent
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
    """Release reserved vehicles and permanently delete an order inside a transaction."""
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


# --- ANALYTICS ---


def _parse_analytics_filters(request):
    """Parse and normalize date range and optional category filter from query params."""
    today = timezone.localdate()
    default_start = today.replace(day=1)

    raw_start = request.GET.get("start_date", "").strip()
    raw_end = request.GET.get("end_date", "").strip()
    raw_category = request.GET.get("category", "").strip()

    try:
        start_date = date.fromisoformat(raw_start) if raw_start else default_start
    except ValueError:
        start_date = default_start

    try:
        end_date = date.fromisoformat(raw_end) if raw_end else today
    except ValueError:
        end_date = today

    # Swap inverted bounds so queries remain inclusive from start_date to end_date
    if start_date > end_date:
        start_date, end_date = end_date, start_date

    selected_category = None
    category_filter = Q()
    if raw_category.isdigit():
        selected_category = Category.objects.filter(pk=int(raw_category)).first()
        if selected_category:
            category_filter = Q(category=selected_category) | Q(category__parent=selected_category)

    return start_date, end_date, selected_category, category_filter


@staff_required
def analytics_dashboard(request):
    """Render the staff analytics shell with initial filter values."""
    start_date, end_date, selected_category, _ = _parse_analytics_filters(request)
    categories = Category.objects.select_related("parent").order_by("parent__name", "name")

    context = {
        "active_tab": "analytics",
        "categories": categories,
        "selected_category_id": selected_category.pk if selected_category else "",
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
    }
    return render(request, "staffconsole/analytics_dashboard.html", context)


@staff_required
def analytics_data_api(request):
    """Return JSON metrics, daily time series, leaderboards, and low-engagement cars."""
    start_date, end_date, selected_category, category_filter = _parse_analytics_filters(request)
    tz = timezone.get_current_timezone()

    # Orders & revenue within date range (completed or confirmed orders only)
    orders_qs = Order.objects.filter(
        created_at__date__gte=start_date,
        created_at__date__lte=end_date,
        status__in=["completed", "confirmed"],
    )

    if selected_category:
        orders_qs = (
            orders_qs.filter(items__car__isnull=False)
            .filter(
                Q(items__car__category=selected_category)
                | Q(items__car__category__parent=selected_category)
            )
            .distinct()
        )

    order_totals = orders_qs.aggregate(
        total_orders=Count("id", distinct=True),
        total_revenue=Sum("total_price"),
    )

    daily_orders_qs = (
        orders_qs.annotate(day=TruncDate("created_at", tzinfo=tz))
        .values("day")
        .annotate(
            orders_count=Count("id", distinct=True),
            revenue=Sum("total_price"),
        )
        .order_by("day")
    )
    daily_map = {
        row["day"].isoformat(): {
            "orders": row["orders_count"],
            "revenue": float(row["revenue"] or 0),
        }
        for row in daily_orders_qs
    }

    # Fill every day in [start_date, end_date] so chart series have no missing dates
    series_labels = []
    series_orders = []
    series_revenue = []
    cursor = start_date
    while cursor <= end_date:
        key = cursor.isoformat()
        entry = daily_map.get(key, {"orders": 0, "revenue": 0.0})
        series_labels.append(key)
        series_orders.append(entry["orders"])
        series_revenue.append(round(entry["revenue"], 2))
        cursor += timedelta(days=1)

    # Cars filtered by category (if selected) for ORM aggregations
    cars_qs = Car.objects.select_related("brand", "category")
    if selected_category:
        cars_qs = cars_qs.filter(category_filter)

    # Top 5 best-selling brands (by units sold and revenue in completed or confirmed orders)
    brand_sales_filter = Q(
        cars__order_items__order__created_at__date__gte=start_date,
        cars__order_items__order__created_at__date__lte=end_date,
        cars__order_items__order__status__in=["completed", "confirmed"],
    )

    if selected_category:
        brand_sales_filter &= (
            Q(cars__category=selected_category) | Q(cars__category__parent=selected_category)
        )

    top_selling_brands_qs = (
        Brand.objects.select_related("country")
        .annotate(
            units_sold=Sum("cars__order_items__quantity", filter=brand_sales_filter),
            sales_revenue=Sum(
                F("cars__order_items__quantity") * F("cars__order_items__unit_price"),
                filter=brand_sales_filter,
            ),
        )
        .filter(units_sold__gt=0)
        .order_by("-units_sold", "-sales_revenue", "name")[:5]
    )
    top_selling_brands = [
        {
            "id": brand.pk,
            "name": brand.name,
            "country": brand.country.name if brand.country else "",
            "units_sold": int(brand.units_sold or 0),
            "revenue": float(brand.sales_revenue or 0),
        }
        for brand in top_selling_brands_qs
    ]

    # Top 5 highest-rated items (average review rating)
    top_rated_qs = (
        cars_qs.annotate(
            avg_rating=Avg("reviews__rating"),
            review_count=Count("reviews"),
        )
        .filter(review_count__gt=0)
        .order_by("-avg_rating", "-review_count", "title")[:5]
    )
    top_rated = [
        {
            "id": car.pk,
            "title": car.title,
            "brand": car.brand.name,
            "avg_rating": round(float(car.avg_rating or 0), 2),
            "review_count": car.review_count,
        }
        for car in top_rated_qs
    ]

    # Items with no views or no sales (within selected category & date range)
    zero_engagement_qs = (
        cars_qs.annotate(
            period_views=Count(
                "views",
                filter=Q(
                    views__viewed_at__date__gte=start_date,
                    views__viewed_at__date__lte=end_date,
                ),
            ),
            period_sales=Count(
                "order_items",
                filter=Q(
                    order_items__order__created_at__date__gte=start_date,
                    order_items__order__created_at__date__lte=end_date,
                    order_items__order__status__in=["completed", "confirmed"],
                ),
            ),
        )
        .filter(Q(period_views=0) | Q(period_sales=0))
        .order_by("title")[:10]
    )
    zero_engagement = [
        {
            "id": car.pk,
            "title": car.title,
            "brand": car.brand.name,
            "views": car.period_views,
            "orders": car.period_sales,
        }
        for car in zero_engagement_qs
    ]

    # New user registrations over time within date range
    registrations_qs = (
        User.objects.filter(
            date_joined__date__gte=start_date,
            date_joined__date__lte=end_date,
        )
        .annotate(day=TruncDate("date_joined", tzinfo=tz))
        .values("day")
        .annotate(count=Count("id"))
        .order_by("day")
    )
    reg_map = {row["day"].isoformat(): row["count"] for row in registrations_qs}
    reg_counts = [reg_map.get(lbl, 0) for lbl in series_labels]

    return JsonResponse(
        {
            "filters": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "category_id": selected_category.pk if selected_category else None,
                "category_name": str(selected_category) if selected_category else "All Categories",
            },
            "summary": {
                "total_orders": int(order_totals["total_orders"] or 0),
                "total_revenue": round(float(order_totals["total_revenue"] or 0), 2),
                "new_users": int(sum(reg_counts)),
            },
            "timeseries": {
                "labels": series_labels,
                "orders": series_orders,
                "revenue": series_revenue,
                "new_users": reg_counts,
            },
            "top_selling_brands": top_selling_brands,
            "top_rated": top_rated,
            "zero_engagement": zero_engagement,
        }
    )