from django.urls import path

from . import views

app_name = "interactions"

urlpatterns = [
    path("wishlist/toggle/<int:car_pk>/", views.toggle_wishlist, name="toggle_wishlist"),
    path("cars/<int:car_pk>/review/", views.submit_review, name="submit_review"),
]