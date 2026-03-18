from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema

from .models import Userx

from .serializers import (
    UserxSerializer,
    UserxRegisterSerializer,
    UserxImageSerializer,
    UserxLoginSerializer,
)


# Register (sign up)
class UserxRegisterView(generics.CreateAPIView):
    queryset = Userx.objects.all()
    serializer_class = UserxRegisterSerializer
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        operation_id="register_user",
        summary="Register New User",
        description="Create a new user account with full name, phone number, and password.",
        tags=["Login"],
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class UserxListView(generics.ListAPIView):
    queryset = Userx.objects.all()
    serializer_class = UserxSerializer
    permission_classes = [permissions.IsAdminUser]

    @extend_schema(
        operation_id="list_users",
        summary="List All Users",
        description="Retrieve a list of all users. Admin access required.",
        tags=["User Management"],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class UserxDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Userx.objects.all()
    serializer_class = UserxSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        operation_id="get_user_detail",
        summary="Get User Details",
        description="Retrieve details of a specific user by ID.",
        tags=["User Management"],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(exclude=True)
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @extend_schema(
        operation_id="partial_update_user",
        summary="Partially Update User",
        description="Partially update user information.",
        tags=["User Management"],
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @extend_schema(
        operation_id="delete_user",
        summary="Delete User",
        description="Delete a user account.",
        tags=["User Management"],
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


class UserxLoginView(TokenObtainPairView):
    serializer_class = UserxLoginSerializer

    @extend_schema(
        operation_id="login_user",
        summary="User Login",
        description="Authenticate user with phone number and password to get access and refresh tokens.",
        tags=["Login"],
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class UserxProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        operation_id="get_user_profile",
        summary="Get User Profile",
        description="Get the profile information of the authenticated user including their image.",
        responses={
            200: UserxSerializer,
            401: {"description": "Unauthorized - Authentication required"},
        },
        tags=["User Management"],
    )
    def get(self, request, *args, **kwargs):
        serializer = UserxSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class UserxImageUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_object(self):
        return self.request.user

    @extend_schema(
        operation_id="upload_user_image",
        summary="Upload User Image",
        description="Upload an image for the authenticated user.",
        methods=["POST", "PATCH"],
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "image": {
                        "type": "string",
                        "format": "binary",
                        "description": "Image file to upload (JPG, PNG, GIF, etc.)",
                    }
                },
                "required": ["image"],
            }
        },
        responses={
            200: UserxImageSerializer,
            400: {"description": "Bad request - Invalid image file"},
            401: {"description": "Unauthorized - Authentication required"},
        },
        tags=["User Management"],
    )
    def patch(self, request, *args, **kwargs):
        user = self.get_object()
        serializer = UserxImageSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserxLogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        operation_id="logout_user",
        summary="User Logout",
        description="Logout the authenticated user by blacklisting their refresh token. This invalidates the current session.",
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "refresh": {
                        "type": "string",
                        "description": "Refresh token to blacklist",
                    }
                },
                "required": ["refresh"],
            }
        },
        responses={
            200: {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "example": "Successfully logged out"},
                },
            },
            400: {"description": "Bad request - Invalid refresh token"},
            401: {"description": "Unauthorized - Authentication required"},
        },
        tags=["Login"],
    )
    def post(self, request, *args, **kwargs):
        try:
            refresh_token = request.data.get("refresh")
            if not refresh_token:
                return Response(
                    {"error": "Refresh token is required"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response(
                {"message": "Successfully logged out"},
                status=status.HTTP_200_OK,
            )
        except Exception:
            return Response(
                {"error": "Invalid refresh token"},
                status=status.HTTP_400_BAD_REQUEST,
            )
