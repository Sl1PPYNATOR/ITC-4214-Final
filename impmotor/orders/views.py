from django.http import HttpResponse


def cart_detail(request):
    return HttpResponse("Shopping cart (coming soon)")


def cart_add(request, car_pk):
    return HttpResponse(f"Add to cart #{car_pk}")


def cart_remove(request, car_pk):
    return HttpResponse(f"Remove from cart #{car_pk}")


def order_create(request, car_pk):
    return HttpResponse(f"Order create #{car_pk} (coming soon)")


def checkout_view(request):
    return HttpResponse("Checkout (coming soon)")


def order_list(request):
    return HttpResponse("My orders (coming soon)")


def order_detail(request, pk):
    return HttpResponse(f"Order detail #{pk} (coming soon)")


def manage_orders(request):
    return HttpResponse("Manage orders (coming soon)")