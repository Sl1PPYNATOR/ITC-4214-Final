from django.urls import path

from . import views

app_name = "catalogue"

urlpatterns = [
    path("", views.car_list, name="car_list"),
    path("cars/<int:pk>/", views.car_detail, name="car_detail"),
    path("manage/cars/add/", views.car_create, name="car_create"),
    path("manage/cars/<int:pk>/edit/", views.car_update, name="car_update"),
    path("manage/cars/<int:pk>/delete/", views.car_delete, name="car_delete"),
]