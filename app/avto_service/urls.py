from django.urls import path
from .views import (
    AutoServiceListView,
    AutoServiceCreateView,
    AutoServiceDetailView,
    MyServicesView,
    nearest_services,
    CashPaymentCreateView,
    ReviewCategoryListView,
    ReviewListView,
    ReviewCreateView,
    ReviewDetailView,
    ReviewResponseCreateView,
    ReviewLikeView,
    service_rating_stats,
    ServiceImageView,
)

urlpatterns = [
    # Auto Service endpoints
    path("", AutoServiceListView.as_view(), name="service-list"),
    path("my/", MyServicesView.as_view(), name="my-services"),
    path("create/", AutoServiceCreateView.as_view(), name="service-create"),
    path("<int:pk>/", AutoServiceDetailView.as_view(), name="service-detail"),
    path("nearest/", nearest_services, name="service-nearest"),
    path("payments/cash/", CashPaymentCreateView.as_view(), name="cash-payment"),
    # Review endpoints
    path("reviews/categories/", ReviewCategoryListView.as_view(), name="review-categories"),
    path("reviews/", ReviewCreateView.as_view(), name="review-create"),
    path("reviews/<int:pk>/", ReviewDetailView.as_view(), name="review-detail"),
    path("reviews/like/", ReviewLikeView.as_view(), name="review-like"),
    path("reviews/response/", ReviewResponseCreateView.as_view(), name="review-response"),
    path("<int:service_id>/reviews/", ReviewListView.as_view(), name="service-reviews"),
    path("<int:service_id>/rating-stats/", service_rating_stats, name="service-rating-stats"),
    # Service Image endpoints
    path("<int:service_id>/images/", ServiceImageView.as_view(), name="service-image-upload"),
]
