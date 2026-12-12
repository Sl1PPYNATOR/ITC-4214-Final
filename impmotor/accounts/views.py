from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from catalogue.models import CarView, SearchLog
from interactions.models import CarReview, WishlistItem
from interactions.recommender import get_recommended_cars
from orders.models import Order
from .forms import (
    ProfileUpdateForm,
    RegisterForm,
    StyledPasswordChangeForm,
    UserEmailForm,
)
from .models import UserProfile


def register_view(request):
    """Register a new user account, log them in immediately, and redirect home."""
    if request.user.is_authenticated:
        return redirect("home:index")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to Imperium Motoring, {user.username}!")
            return redirect("home:index")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile_view(request):
    """Allow the logged-in user to update their profile details or change their password."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    user_form = UserEmailForm(instance=request.user)
    profile_form = ProfileUpdateForm(instance=profile)
    password_form = StyledPasswordChangeForm(user=request.user)

    if request.method == "POST":
        if "change_password" in request.POST:
            password_form = StyledPasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                user = password_form.save()
                # Keep the current session active after password rotation
                update_session_auth_hash(request, user)
                messages.success(request, "Your password has been updated.")
                return redirect("accounts:profile")
        else:
            user_form = UserEmailForm(request.POST, instance=request.user)
            profile_form = ProfileUpdateForm(request.POST, instance=profile)
            if user_form.is_valid() and profile_form.is_valid():
                user_form.save()
                profile_form.save()
                messages.success(request, "Your profile has been updated.")
                return redirect("accounts:dashboard")

    return render(
        request,
        "accounts/profile.html",
        {
            "user_form": user_form,
            "profile_form": profile_form,
            "password_form": password_form,
            "profile": profile,
        },
    )


@login_required
def dashboard_view(request):
    """Render the current user's personal activity dashboard (wishlist, reviews, history, orders)."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    # 1. User's Wishlist (scoped to request.user)
    wishlist_items = (
        WishlistItem.objects.filter(user=request.user)
        .select_related("car", "car__brand", "car__category")
        .order_by("-created_at")
    )

    # 2. User's Reviews (scoped to request.user)
    user_reviews = (
        CarReview.objects.filter(user=request.user)
        .select_related("car", "car__brand")
        .order_by("-updated_at")
    )

    # 3. Recently Viewed Cars (deduplicated by car_id while keeping newest view order)
    recent_views_qs = (
        CarView.objects.filter(user=request.user)
        .select_related("car", "car__brand", "car__category")
        .order_by("-viewed_at")[:25]
    )
    seen_car_ids = set()
    recent_views = []
    for view in recent_views_qs:
        if view.car_id not in seen_car_ids:
            seen_car_ids.add(view.car_id)
            recent_views.append(view)
        if len(recent_views) >= 6:
            break

    # 4. Recent Searches (ignore empty search logs where neither query nor brand was set)
    recent_searches = (
        SearchLog.objects.filter(user=request.user)
        .exclude(query="", brand_filter="")
        .order_by("-searched_at")[:6]
    )

    # 5. Personalized Recommendations
    recommendations = get_recommended_cars(request.user, limit=4)

    # 6. Order Counts (Active = pending + confirmed; History = completed + cancelled)
    active_orders_count = Order.objects.filter(
        user=request.user,
        status__in=["pending", "confirmed"],
    ).count()
    history_orders_count = Order.objects.filter(
        user=request.user,
        status__in=["completed", "cancelled"],
    ).count()

    context = {
        "profile": profile,
        "wishlist_items": wishlist_items[:6],
        "wishlist_count": wishlist_items.count(),
        "user_reviews": user_reviews[:5],
        "reviews_count": user_reviews.count(),
        "recent_views": recent_views,
        "views_count": CarView.objects.filter(user=request.user).values("car_id").distinct().count(),
        "recent_searches": recent_searches,
        "recommendations": recommendations,
        "active_orders_count": active_orders_count,
        "history_orders_count": history_orders_count,
    }
    return render(request, "accounts/dashboard.html", context)