from django.urls import path
from app.userx.views import (
    UserxRegisterView,
    UserxListView,
    UserxDetailView,
    UserxLoginView,
    UserxProfileView,
    UserxImageUploadView,
    UserxLogoutView,
)

urlpatterns = [
    # path("register/", UserxRegisterView.as_view(), name="userx-register"),
    # path("", UserxListView.as_view(), name="userx-list"),
    # path("<int:pk>/", UserxDetailView.as_view(), name="userx-detail"),
    path("register/", UserxRegisterView.as_view(), name="userx-register"),
    path("login/", UserxLoginView.as_view(), name="userx-login"),
    path("logout/", UserxLogoutView.as_view(), name="userx-logout"),
    path("profile/", UserxProfileView.as_view(), name="userx-profile"),
    path("upload-image/", UserxImageUploadView.as_view(), name="userx-upload-image"),
    path("", UserxListView.as_view(), name="userx-list"),
    path("<int:pk>/", UserxDetailView.as_view(), name="userx-detail"),
]
