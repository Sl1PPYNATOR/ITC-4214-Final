from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import UserProfile
from catalogue.models import Car
from .forms import CheckoutForm
from .models import Order, OrderItem


def _get_cart_ids(session):
    """Normalize session cart storage into a list of integer vehicle IDs.
    Supports both legacy dict-based carts and list-based session carts."""
    raw_cart = session.get("cart", [])
    if isinstance(raw_cart, dict):
        return [int(k) for k in raw_cart.keys()]
    return [int(pk) for pk in raw_cart]


def _save_cart_ids(session, car_ids):
    """Persist deduplicated integer car IDs and mark the session modified."""
    session["cart"] = list(dict.fromkeys(int(pk) for pk in car_ids))
    session.modified = True


def cart_detail(request):
    """Display vehicles currently in the session cart and compute subtotal/availability flags."""
    cart_ids = _get_cart_ids(request.session)
    cars_qs = Car.objects.filter(pk__in=cart_ids).select_related("brand", "category")
    car_map = {car.pk: car for car in cars_qs}

    # Prune any stored IDs that no longer exist in the catalogue
    valid_ids = [pk for pk in cart_ids if pk in car_map]
    if valid_ids != cart_ids:
        _save_cart_ids(request.session, valid_ids)

    cart_cars = [car_map[pk] for pk in valid_ids]
    total_price = sum((car.price for car in cart_cars), Decimal("0.00"))
    has_unavailable = any(not car.is_available for car in cart_cars)

    return render(
        request,
        "orders/cart_detail.html",
        {
            "cart_cars": cart_cars,
            "total_price": total_price,
            "has_unavailable": has_unavailable,
        },
    )


@login_required
def order_list(request):
    """List the current user's orders filtered by active, history, or all tabs."""
    tab = request.GET.get("tab", "all")
    history_status = request.GET.get("history_status", "all")

    # Scope strictly to request.user so users can only view their own orders
    qs = (
        Order.objects.filter(user=request.user)
        .prefetch_related("items", "items__car", "items__car__brand")
        .order_by("-created_at")
    )

    if tab == "active":
        orders = qs.filter(status__in=["pending", "confirmed"])
        page_heading = "Active Orders"
        page_subtitle = "Orders currently pending review or confirmed for processing."
    elif tab == "history":
        if history_status == "completed":
            orders = qs.filter(status="completed")
        elif history_status == "cancelled":
            orders = qs.filter(status="cancelled")
        else:
            orders = qs.filter(status__in=["completed", "cancelled"])
        page_heading = "Order History"
        page_subtitle = "Completed and cancelled orders."
    else:
        tab = "all"
        orders = qs
        page_heading = "My Orders"
        page_subtitle = "View your saved orders and purchased vehicles."

    return render(
        request,
        "orders/order_list.html",
        {
            "orders": orders,
            "tab": tab,
            "history_status": history_status,
            "page_heading": page_heading,
            "page_subtitle": page_subtitle,
        },
    )


@require_POST
def cart_add(request, car_pk):
    """Add an available vehicle to the user's session cart."""
    car = get_object_or_404(Car, pk=car_pk)
    if not car.is_available:
        messages.error(request, "This vehicle is currently unavailable and cannot be added to the cart.")
        return redirect("catalogue:car_detail", pk=car.pk)

    cart_ids = _get_cart_ids(request.session)
    if car.pk in cart_ids:
        messages.info(request, f"{car.title} is already in your cart.")
    else:
        cart_ids.append(car.pk)
        _save_cart_ids(request.session, cart_ids)
        messages.success(request, f"Added {car.title} to your cart.")

    return redirect("orders:cart_detail")


@require_POST
def cart_remove(request, car_pk):
    """Remove a specific vehicle from the session cart."""
    cart_ids = [cid for cid in _get_cart_ids(request.session) if cid != car_pk]
    _save_cart_ids(request.session, cart_ids)
    messages.info(request, "Vehicle removed from your cart.")
    return redirect("orders:cart_detail")


@require_POST
def cart_clear(request):
    """Empty all items from the session cart."""
    _save_cart_ids(request.session, [])
    messages.info(request, "Your cart has been cleared.")
    return redirect("orders:cart_detail")


@require_POST
def order_create(request, car_pk):
    """Quick single-vehicle reservation: adds the vehicle to the cart and goes to checkout."""
    car = get_object_or_404(Car, pk=car_pk)
    if not car.is_available:
        messages.error(request, "This vehicle is no longer available.")
        return redirect("catalogue:car_detail", pk=car.pk)

    cart_ids = _get_cart_ids(request.session)
    if car.pk not in cart_ids:
        cart_ids.append(car.pk)
        _save_cart_ids(request.session, cart_ids)

    return redirect("orders:checkout")


@login_required
def checkout_view(request):
    """Validate cart items, prefill profile details, and atomically create a pending order."""
    cart_ids = _get_cart_ids(request.session)
    if not cart_ids:
        messages.warning(request, "Your cart is empty.")
        return redirect("orders:cart_detail")

    cart_cars = list(Car.objects.filter(pk__in=cart_ids).select_related("brand", "category"))
    if not cart_cars:
        _save_cart_ids(request.session, [])
        messages.warning(request, "Your cart is empty.")
        return redirect("orders:cart_detail")

    if any(not car.is_available for car in cart_cars):
        messages.error(
            request,
            "One or more vehicles in your cart are unavailable. Please remove them before checking out.",
        )
        return redirect("orders:cart_detail")

    total_price = sum((car.price for car in cart_cars), Decimal("0.00"))
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Lock car rows inside a transaction to prevent concurrent double-booking
            with transaction.atomic():
                locked_cars = list(Car.objects.select_for_update().filter(pk__in=cart_ids))
                if len(locked_cars) != len(cart_ids) or any(not c.is_available for c in locked_cars):
                    messages.error(
                        request,
                        "One of the vehicles in your cart just became unavailable. Please review your cart.",
                    )
                    return redirect("orders:cart_detail")

                order = form.save(commit=False)
                order.user = request.user
                order.status = "pending"
                order.save()

                for car in locked_cars:
                    OrderItem.objects.create(
                        order=order,
                        car=car,
                        quantity=1,
                        unit_price=car.price,
                    )

                order.recalculate_total()
                # Reserve ordered vehicles so other users cannot purchase them while pending/confirmed
                Car.objects.filter(pk__in=[c.pk for c in locked_cars]).update(is_available=False)
                _save_cart_ids(request.session, [])

            messages.success(
                request,
                f"Order #{order.pk} submitted and marked as Pending! A staff member will review and confirm your order.",
            )
            return redirect("orders:order_detail", pk=order.pk)
    else:
        initial_name = request.user.get_full_name() or request.user.username
        form = CheckoutForm(
            initial={
                "full_name": initial_name,
                "email": request.user.email,
                "phone": profile.phone,
                "delivery_city": profile.city,
            }
        )

    return render(
        request,
        "orders/checkout.html",
        {
            "form": form,
            "cart_cars": cart_cars,
            "total_price": total_price,
        },
    )


@login_required
def order_detail(request, pk):
    """Display details for a single order owned by the logged-in user."""
    order = get_object_or_404(
        Order.objects.prefetch_related("items", "items__car", "items__car__brand", "items__car__category"),
        pk=pk,
        user=request.user,
    )
    return render(request, "orders/order_detail.html", {"order": order})


@login_required
def manage_orders(request):
    """Staff-only order list view; non-staff users are redirected to their own orders."""
    if not request.user.is_staff:
        return redirect("orders:order_list")
    orders = Order.objects.select_related("user").prefetch_related("items", "items__car")[:50]
    return render(request, "orders/order_list.html", {"orders": orders, "is_staff_view": True})


@login_required
@require_POST
def order_cancel(request, pk):
    """Cancel an active order owned by the user and restore vehicle availability."""
    order = get_object_or_404(
        Order.objects.prefetch_related("items", "items__car"),
        pk=pk,
        user=request.user,
    )

    if order.status not in ("pending", "confirmed"):
        messages.error(request, f"Order #{order.pk} cannot be cancelled (status: {order.get_status_display()}).")
        return redirect("orders:order_detail", pk=order.pk)

    with transaction.atomic():
        order.status = "cancelled"
        order.save(update_fields=["status", "updated_at"])
        order.sync_car_availability()

    messages.info(request, f"Order #{order.pk} has been cancelled and the vehicle(s) are available again.")
    return redirect("orders:order_detail", pk=order.pk)