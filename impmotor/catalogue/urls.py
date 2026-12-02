from django.urls import path

from . import views

app_name = "catalogue"

urlpatterns = [
    path("", views.car_list, name="car_list"),
    path("<int:pk>/", views.car_detail, name="car_detail"),
    path("add/", views.car_create, name="car_create"),
    path("<int:pk>/edit/", views.car_update, name="car_update"),
    path("<int:pk>/delete/", views.car_delete, name="car_delete"),
    path("analytics/", views.analytics_dashboard, name="analytics_dashboard"),
    path("analytics/data/", views.analytics_data_api, name="analytics_data_api"),
    path("brands/add/", views.brand_create, name="brand_create"),
    path("categories/add/", views.category_create, name="category_create"),
]