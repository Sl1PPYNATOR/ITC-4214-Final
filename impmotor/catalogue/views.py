from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, render

from interactions.forms import CarReviewForm
from interactions.models import CarReview, WishlistItem
from interactions.recommender import get_recommended_cars
from .models import Brand, Car, CarView, Category, SearchLog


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

    reviews = car.reviews.select_related("user").all()
    stats = reviews.aggregate(
        avg_rating=Avg("rating"),
        review_count=Count("id"),
    )

    is_wishlisted = False
    user_review = None
    review_form = None

    if request.user.is_authenticated:
        is_wishlisted = WishlistItem.objects.filter(user=request.user, car=car).exists()
        user_review = reviews.filter(user=request.user).first()
        review_form = CarReviewForm(instance=user_review)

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