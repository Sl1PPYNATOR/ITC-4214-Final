from django.db.models import Avg, Count, Q
from catalogue.models import Car, CarView, SearchLog
from .models import CarReview, WishlistItem


def get_recommended_cars(user, limit=4):
    base_qs = Car.objects.filter(is_available=True).select_related("brand", "category")

    if not user or not user.is_authenticated:
        return list(
            base_qs.annotate(
                avg_rating=Avg("reviews__rating"),
                review_count=Count("reviews"),
            ).order_by("-avg_rating", "-review_count", "-created_at")[:limit]
        )

    liked_or_rated_reviews = CarReview.objects.filter(user=user).select_related("car__brand", "car__category")
    wishlist_items = WishlistItem.objects.filter(user=user).select_related("car__brand", "car__category")
    recent_views = CarView.objects.filter(user=user).select_related("car__brand", "car__category")[:15]
    recent_searches = SearchLog.objects.filter(user=user)[:10]

    preferred_brand_ids = set()
    preferred_category_ids = set()
    preferred_fuels = set()
    interacted_car_ids = set()
    target_prices = []
    search_terms = []

    for item in wishlist_items:
        interacted_car_ids.add(item.car_id)
        preferred_brand_ids.add(item.car.brand_id)
        preferred_category_ids.add(item.car.category_id)
        preferred_fuels.add(item.car.fuel_type)
        if item.car.price:
            target_prices.append(float(item.car.price))

    for rev in liked_or_rated_reviews:
        if rev.rating >= 4:
            preferred_brand_ids.add(rev.car.brand_id)
            preferred_category_ids.add(rev.car.category_id)
            preferred_fuels.add(rev.car.fuel_type)
            if rev.car.price:
                target_prices.append(float(rev.car.price))
        if rev.rating <= 2:
            interacted_car_ids.add(rev.car_id)

    for view in recent_views:
        preferred_brand_ids.add(view.car.brand_id)
        preferred_category_ids.add(view.car.category_id)
        if view.car.price:
            target_prices.append(float(view.car.price))

    for s in recent_searches:
        if s.query:
            search_terms.append(s.query.strip().lower())
        if s.brand_filter:
            search_terms.append(s.brand_filter.strip().lower())

    avg_target_price = sum(target_prices) / len(target_prices) if target_prices else None

    candidates = base_qs.exclude(id__in=interacted_car_ids).annotate(
        avg_rating=Avg("reviews__rating"),
        review_count=Count("reviews"),
    )

    scored = []
    for car in candidates:
        score = 0.0
        if car.brand_id in preferred_brand_ids:
            score += 3.0
        if car.category_id in preferred_category_ids:
            score += 2.5
        if car.fuel_type in preferred_fuels:
            score += 1.0

        if avg_target_price and car.price:
            price_val = float(car.price)
            diff_ratio = abs(price_val - avg_target_price) / max(avg_target_price, 1.0)
            if diff_ratio <= 0.25:
                score += 2.0
            elif diff_ratio <= 0.5:
                score += 1.0

        haystack = f"{car.title} {car.model_name} {car.brand.name} {car.category.name} {car.color}".lower()
        for term in search_terms:
            if term and term in haystack:
                score += 1.5
                break

        if car.avg_rating:
            score += float(car.avg_rating) * 0.4

        scored.append((score, car))

    scored.sort(key=lambda pair: (-pair[0], -pair[1].created_at.timestamp()))
    return [car for _, car in scored[:limit]]