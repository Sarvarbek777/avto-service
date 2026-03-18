from django.urls import path

from django.urls import path
from . import views

urlpatterns = [
    # Shop
    path("shops/", views.ShopCreateView.as_view(), name="shop-create"),
    path("shops/<int:pk>/", views.ShopUpdateView.as_view(), name="shop-update"),
    path("my/shop/", views.MyShopView.as_view(), name="my-shop"),

    # Products
    path("products/", views.ProductCreateView.as_view(), name="product-create"),
    path("products/<int:pk>/", views.ProductUpdateView.as_view(), name="product-update"),
    path("products/<int:pk>/delete/", views.ProductDeleteView.as_view(), name="product-delete"),
    path("my/products/", views.MyProductsView.as_view(), name="my-products"),

    # Reservations
    path("my/product-reservations/", views.MyReservationsView.as_view(), name="my-reservations"),
    path("product-reservations/<int:pk>/status/", views.ReservationStatusUpdateView.as_view(), name="reservation-status-update"),
]
