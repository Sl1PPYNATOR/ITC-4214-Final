from django.urls import path
from . import views

app_name = "staffconsole"

urlpatterns = [
    # Default landing page -> Vehicles list
    path("", views.vehicle_list, name="dashboard"),

    # Vehicles (Create, Update, Delete)
    path("vehicles/", views.vehicle_list, name="vehicle_list"),
    path("vehicles/add/", views.vehicle_create, name="vehicle_create"),
    path("vehicles/<int:pk>/edit/", views.vehicle_update, name="vehicle_update"),
    path("vehicles/<int:pk>/delete/", views.vehicle_delete, name="vehicle_delete"),

    # Brands (Create, Update, Delete)
    path("brands/", views.brand_list, name="brand_list"),
    path("brands/add/", views.brand_create, name="brand_create"),
    path("brands/<int:pk>/edit/", views.brand_update, name="brand_update"),
    path("brands/<int:pk>/delete/", views.brand_delete, name="brand_delete"),

    # Categories (Create, Update, Delete)
    path("categories/", views.category_list, name="category_list"),
    path("categories/add/", views.category_create, name="category_create"),
    path("categories/<int:pk>/edit/", views.category_update, name="category_update"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),

    # Countries (Create, Update, Delete)
    path("countries/", views.country_list, name="country_list"),
    path("countries/add/", views.country_create, name="country_create"),
    path("countries/<int:pk>/edit/", views.country_update, name="country_update"),
    path("countries/<int:pk>/delete/", views.country_delete, name="country_delete"),

    # Users (Create, Update, Delete)
    path("users/", views.user_list, name="user_list"),
    path("users/add/", views.user_create, name="user_create"),
    path("users/<int:pk>/edit/", views.user_update, name="user_update"),
    path("users/<int:pk>/delete/", views.user_delete, name="user_delete"),

    # Analytics (Requirement 10)
    path("analytics/", views.analytics_dashboard, name="analytics_dashboard"),
    path("analytics/data/", views.analytics_data_api, name="analytics_data_api"),
]