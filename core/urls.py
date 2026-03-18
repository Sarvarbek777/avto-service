from django.contrib import admin
from django.http.response import JsonResponse
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularSwaggerView, SpectacularAPIView
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenVerifyView


from rest_framework import serializers

class HealthCheckSerializer(serializers.Serializer):
    ok = serializers.BooleanField()

@extend_schema(
    operation_id="health_check",
    summary="Health Check",
    description="Check if the API is running and healthy.",
    responses={200: HealthCheckSerializer},
    tags=['System']
)
@api_view(['GET'])
def home(request):
    return Response({"ok": True})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home),
    path("api/service/", include("app.avto_service.urls")),
    path("api/userx/", include("app.userx.urls")),
    path("api/market/", include("app.market.urls")),
    path("swagger/", SpectacularAPIView.as_view(), name="swagger"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="swagger"), name="swagger-ui"),
]

# JWT Authentication endpoints
class TaggedTokenObtainPairView(TokenObtainPairView):
    @extend_schema(
        operation_id="obtain_token_pair",
        summary="Obtain Token Pair",
        description="Obtain access and refresh tokens by providing valid credentials.",
        tags=['Authentication']
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

class TaggedTokenRefreshView(TokenRefreshView):
    @extend_schema(
        operation_id="refresh_token",
        summary="Refresh Token",
        description="Refresh an access token using a valid refresh token.",
        tags=['Authentication']
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

class TaggedTokenVerifyView(TokenVerifyView):
    @extend_schema(
        operation_id="verify_token",
        summary="Verify Token",
        description="Verify if a token is valid.",
        tags=['Authentication']
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

urlpatterns += [
    path("api/auth/token/", TaggedTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TaggedTokenRefreshView.as_view(), name="token_refresh"),
    path("api/auth/token/verify/", TaggedTokenVerifyView.as_view(), name="token_verify"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
