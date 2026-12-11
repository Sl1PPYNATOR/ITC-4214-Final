from django.urls import path
from . import views

app_name = "staffconsole"

urlpatterns = [
    # Default landing page: Vehicles list
    path("", views.vehicle_list, name="dashboard"),

    # Vehicles
    path("vehicles/", views.vehicle_list, name="vehicle_list"),
    path("vehicles/add/", views.vehicle_create, name="vehicle_create"),
    path("vehicles/<int:pk>/edit/", views.vehicle_update, name="vehicle_update"),
    path("vehicles/<int:pk>/delete/", views.vehicle_delete, name="vehicle_delete"),

    # Brands
    path("brands/", views.brand_list, name="brand_list"),
    path("brands/add/", views.brand_create, name="brand_create"),
    path("brands/<int:pk>/edit/", views.brand_update, name="brand_update"),
    path("brands/<int:pk>/delete/", views.brand_delete, name="brand_delete"),

    # Categories
    path("categories/", views.category_list, name="category_list"),
    path("categories/add/", views.category_create, name="category_create"),
    path("categories/<int:pk>/edit/", views.category_update, name="category_update"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),

    # Countries
    path("countries/", views.country_list, name="country_list"),
    path("countries/add/", views.country_create, name="country_create"),
    path("countries/<int:pk>/edit/", views.country_update, name="country_update"),
    path("countries/<int:pk>/delete/", views.country_delete, name="country_delete"),

    # Users
    path("users/", views.user_list, name="user_list"),
    path("users/add/", views.user_create, name="user_create"),
    path("users/<int:pk>/edit/", views.user_update, name="user_update"),
    path("users/<int:pk>/delete/", views.user_delete, name="user_delete"),

    # Analytics
    path("analytics/", views.analytics_dashboard, name="analytics_dashboard"),
    path("analytics/data/", views.analytics_data_api, name="analytics_data_api"),

    # Contact Messages
    path("messages/", views.message_list, name="message_list"),
    path("messages/<int:pk>/toggle-read/", views.message_toggle_read, name="message_toggle_read"),
    path("messages/<int:pk>/delete/", views.message_delete, name="message_delete"),
    path("messages/<int:pk>/", views.message_detail, name="message_detail"),

    # Interactions
    path("reviews/", views.review_list, name="review_list"),
    path("reviews/<int:pk>/delete/", views.review_delete, name="review_delete"),
    path("wishlists/", views.wishlist_list, name="wishlist_list"),
    path("wishlists/<int:pk>/delete/", views.wishlist_delete, name="wishlist_delete"),
    path("reviews/<int:pk>/", views.review_detail, name="review_detail"),

    # Orders
    path("orders/", views.order_list, name="order_list"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
    path("orders/<int:pk>/delete/", views.order_delete, name="order_delete"),
]