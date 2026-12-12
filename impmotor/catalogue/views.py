import json
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, render

from interactions.forms import CarReviewForm
from interactions.models import CarReview, WishlistItem
from interactions.recommender import get_recommended_cars
from .models import Brand, Car, CarView, Category, Country, SearchLog


def _parse_int(value):
    """Safely parse a query string value into an int, returning None if blank or invalid."""
    try:
        return int(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def car_list(request):
    """Filter, sort, and display catalogue vehicles along with filter dropdown options."""
    # Preload foreign keys to avoid N+1 queries when rendering car cards and badges
    cars = Car.objects.select_related(
        "brand", "brand__country", "category", "category__parent"
    ).all()

    # Read string filter and sort parameters from the GET query string
    query = request.GET.get("q", "").strip()
    selected_brand = request.GET.get("brand", "").strip()
    selected_category = request.GET.get("category", "").strip()
    selected_subcategory = request.GET.get("subcategory", "").strip()
    selected_country = request.GET.get("country", "").strip()
    selected_fuel = request.GET.get("fuel", "").strip()
    selected_transmission = request.GET.get("transmission", "").strip()
    selected_engine = request.GET.get("engine", "").strip()
    selected_availability = request.GET.get("availability", "all").strip()
    sort_by = request.GET.get("sort", "newest").strip()

    # Parse numeric range filters safely so malformed inputs don't raise 400/500 errors
    min_year = _parse_int(request.GET.get("min_year"))
    max_year = _parse_int(request.GET.get("max_year"))
    min_price = _parse_int(request.GET.get("min_price"))
    max_price = _parse_int(request.GET.get("max_price"))
    min_mileage = _parse_int(request.GET.get("min_mileage"))
    max_mileage = _parse_int(request.GET.get("max_mileage"))
    min_hp = _parse_int(request.GET.get("min_hp"))
    max_hp = _parse_int(request.GET.get("max_hp"))
    min_displacement = _parse_int(request.GET.get("min_displacement"))
    max_displacement = _parse_int(request.GET.get("max_displacement"))

    # Case-insensitive keyword search across vehicle title, model, brand, color, and description
    if query:
        cars = cars.filter(
            Q(title__icontains=query)
            | Q(model_name__icontains=query)
            | Q(brand__name__icontains=query)
            | Q(color__icontains=query)
            | Q(description__icontains=query)
        )

    if selected_brand:
        cars = cars.filter(brand__slug=selected_brand)

    # Top-level category + optional subcategory:
    # - Subcategory selected -> filter strictly to that subcategory
    # - Only top-level category selected -> include cars directly in it OR in any of its subcategories
    if selected_subcategory:
        cars = cars.filter(category__slug=selected_subcategory)
    elif selected_category:
        cars = cars.filter(
            Q(category__slug=selected_category) | Q(category__parent__slug=selected_category)
        )

    # Match country by ISO code or primary key case-insensitively
    if selected_country:
        cars = cars.filter(
            Q(brand__country__code__iexact=selected_country)
            | Q(brand__country__pk__iexact=selected_country)
        )

    if selected_fuel:
        cars = cars.filter(fuel_type=selected_fuel)

    if selected_transmission:
        cars = cars.filter(transmission=selected_transmission)

    if selected_engine:
        cars = cars.filter(engine_type=selected_engine)

    if selected_availability == "available":
        cars = cars.filter(is_available=True)
    elif selected_availability == "unavailable":
        cars = cars.filter(is_available=False)

    # Apply inclusive lower/upper bounds for numeric specs
    if min_year is not None:
        cars = cars.filter(year__gte=min_year)
    if max_year is not None:
        cars = cars.filter(year__lte=max_year)

    if min_price is not None:
        cars = cars.filter(price__gte=min_price)
    if max_price is not None:
        cars = cars.filter(price__lte=max_price)

    if min_mileage is not None:
        cars = cars.filter(mileage__gte=min_mileage)
    if max_mileage is not None:
        cars = cars.filter(mileage__lte=max_mileage)

    if min_hp is not None:
        cars = cars.filter(horsepower__gte=min_hp)
    if max_hp is not None:
        cars = cars.filter(horsepower__lte=max_hp)

    if min_displacement is not None:
        cars = cars.filter(engine_displacement__gte=min_displacement)
    if max_displacement is not None:
        cars = cars.filter(engine_displacement__lte=max_displacement)

    # Map sort keys to deterministic ORM ordering tuples (with title tie-breaker)
    sort_map = {
        "newest": ("-created_at", "title"),
        "price_asc": ("price", "title"),
        "price_desc": ("-price", "title"),
        "year_desc": ("-year", "title"),
        "year_asc": ("year", "title"),
        "mileage_asc": ("mileage", "title"),
        "mileage_desc": ("-mileage", "title"),
        "hp_desc": ("-horsepower", "title"),
        "hp_asc": ("horsepower", "title"),
        "displacement_desc": ("-engine_displacement", "title"),
        "displacement_asc": ("engine_displacement", "title"),
    }
    cars = cars.order_by(*sort_map.get(sort_by, ("-created_at", "title")))

    # Record search/brand queries for search analytics (truncated to field max lengths)
    if query or selected_brand:
        SearchLog.objects.create(
            user=request.user if request.user.is_authenticated else None,
            query=query[:120],
            brand_filter=selected_brand[:80],
        )

    # Build parent -> subcategories lookup serialized as JSON for dynamic filtering in car_list.js
    top_categories = Category.objects.filter(parent__isnull=True).order_by("name")
    subcategories = Category.objects.filter(parent__isnull=False).select_related("parent").order_by("name")

    subcategory_map = {}
    for sub in subcategories:
        subcategory_map.setdefault(sub.parent.slug, []).append(
            {"slug": sub.slug, "name": sub.name}
        )

    context = {
        "cars": cars,
        "brands": Brand.objects.all(),
        "top_categories": top_categories,
        "subcategory_map_json": json.dumps(subcategory_map),
        "countries": Country.objects.all(),
        "fuel_choices": Car.FUEL_CHOICES,
        "transmission_choices": Car.TRANSMISSION_CHOICES,
        "engine_choices": Car.ENGINE_CHOICES,
        "query": query,
        "selected_brand": selected_brand,
        "selected_category": selected_category,
        "selected_subcategory": selected_subcategory,
        "selected_country": selected_country,
        "selected_fuel": selected_fuel,
        "selected_transmission": selected_transmission,
        "selected_engine": selected_engine,
        "selected_availability": selected_availability,
        "sort_by": sort_by,
        # Preserve raw query strings so inputs retain what the user typed
        "min_year": request.GET.get("min_year", ""),
        "max_year": request.GET.get("max_year", ""),
        "min_price": request.GET.get("min_price", ""),
        "max_price": request.GET.get("max_price", ""),
        "min_mileage": request.GET.get("min_mileage", ""),
        "max_mileage": request.GET.get("max_mileage", ""),
        "min_hp": request.GET.get("min_hp", ""),
        "max_hp": request.GET.get("max_hp", ""),
        "min_displacement": request.GET.get("min_displacement", ""),
        "max_displacement": request.GET.get("max_displacement", ""),
    }
    return render(request, "catalogue/car_list.html", context)


def car_detail(request, pk):
    """Display a single vehicle's details, reviews, wishlist state, and recommendations."""
    car = get_object_or_404(Car.objects.select_related("brand", "category"), pk=pk)

    # Log a view event for analytics and recommendation tracking
    CarView.objects.create(
        car=car,
        user=request.user if request.user.is_authenticated else None,
    )

    # Fetch reviews with author info and aggregate rating stats in the database
    reviews = car.reviews.select_related("user").all()
    stats = reviews.aggregate(
        avg_rating=Avg("rating"),
        review_count=Count("id"),
    )

    is_wishlisted = False
    user_review = None
    review_form = None

    # Populate current user's wishlist status and existing review form if signed in
    if request.user.is_authenticated:
        is_wishlisted = WishlistItem.objects.filter(user=request.user, car=car).exists()
        user_review = reviews.filter(user=request.user).first()
        review_form = CarReviewForm(instance=user_review)

    # Exclude the currently viewed car and cap recommendations at 4 items
    recommended_cars = [
        rec for rec in get_recommended_cars(request.user, limit=5) if rec.pk != car.pk
    ][:4]

    return render(
        request,
        "catalogue/car_detail.html",
        {
            "car": car,
            "reviews": reviews,
            "avg_rating": round(stats["avg_rating"] or 0, 1),
            "review_count": stats["review_count"] or 0,
            "wishlist_count": car.wishlisted_by.count(),
            "is_wishlisted": is_wishlisted,
            "user_review": user_review,
            "review_form": review_form,
            "recommended_cars": recommended_cars,
        },
    )