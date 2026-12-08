from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    path("", views.order_list, name="order_list"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:car_pk>/", views.cart_add, name="cart_add"),
    path("cart/remove/<int:car_pk>/", views.cart_remove, name="cart_remove"),
    path("cart/clear/", views.cart_clear, name="cart_clear"),
    path("create/<int:car_pk>/", views.order_create, name="order_create"),
    path("checkout/", views.checkout_view, name="checkout"),
    path("manage/", views.manage_orders, name="manage_orders"),
    path("<int:pk>/", views.order_detail, name="order_detail"),
    path("<int:pk>/cancel/", views.order_cancel, name="order_cancel"),
]