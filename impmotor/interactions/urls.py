from django.urls import path
from . import views

app_name = "interactions"

urlpatterns = [
    path("wishlist/<int:car_pk>/toggle/", views.toggle_wishlist, name="toggle_wishlist"),
    path("car/<int:car_pk>/review/", views.submit_review, name="submit_review"),
]