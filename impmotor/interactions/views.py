from django.shortcuts import render

# Create your views here.
from django.http import HttpResponse


def wishlist_view(request):
    return HttpResponse("Wishlist (coming soon)")


def toggle_wishlist(request, car_pk):
    return HttpResponse(f"Toggle wishlist #{car_pk}")


def submit_review(request, car_pk):
    return HttpResponse(f"Submit review #{car_pk}")