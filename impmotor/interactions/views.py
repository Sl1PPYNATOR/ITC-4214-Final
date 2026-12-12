from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from catalogue.models import Car
from .forms import CarReviewForm
from .models import CarReview, WishlistItem


@login_required
@require_POST
def toggle_wishlist(request, car_pk):
    """Add or remove a vehicle from the logged-in user's wishlist and return JSON state."""
    car = get_object_or_404(Car, pk=car_pk)
    item, created = WishlistItem.objects.get_or_create(user=request.user, car=car)
    if not created:
        item.delete()
        wishlisted = False
    else:
        wishlisted = True

    return JsonResponse({
        "ok": True,
        "wishlisted": wishlisted,
        "wishlist_count": car.wishlisted_by.count(),
    })


@login_required
@require_POST
def submit_review(request, car_pk):
    """Create or update the logged-in user's rating/review for a vehicle via AJAX."""
    car = get_object_or_404(Car, pk=car_pk)

    # Scope to (request.user, car) so each user only creates or updates their own review
    existing = CarReview.objects.filter(user=request.user, car=car).first()
    form = CarReviewForm(request.POST, instance=existing)

    if not form.is_valid():
        return JsonResponse({"ok": False, "errors": form.errors}, status=400)

    # Explicitly assign user and car before saving to prevent tampering via POST data
    review = form.save(commit=False)
    review.user = request.user
    review.car = car
    review.save()

    # Recompute aggregate rating and review count across all reviews for this vehicle
    stats = car.reviews.aggregate(
        avg_rating=Avg("rating"),
        review_count=Count("id"),
    )

    return JsonResponse({
        "ok": True,
        "review": {
            "username": request.user.username,
            "rating": review.rating,
            "comment": review.comment,
            "updated_at": review.updated_at.strftime("%b %d, %Y %H:%M"),
        },
        "avg_rating": round(stats["avg_rating"] or 0, 1),
        "review_count": stats["review_count"] or 0,
    })