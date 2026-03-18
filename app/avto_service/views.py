from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from .models import AutoService, Review, ReviewCategory, ReviewLike, ServiceImage
from .serializers import (
    AutoServiceSerializer,
    AutoServiceDetailSerializer,
    AutoServiceListSerializer,
    AutoServiceCreateSerializer,
    CashPaymentSerializer,
    ReviewSerializer,
    ReviewCreateSerializer,
    ReviewListSerializer,
    ReviewResponseSerializer,
    ReviewLikeSerializer,
    ReviewCategorySerializer,
    ServiceImageSerializer,
)
from .filters import AutoServiceFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import serializers


class AutoServiceListView(generics.ListAPIView):
    queryset = AutoService.objects.filter(is_active=True, status="enabled").select_related(
        "category", "owner"
    )
    serializer_class = AutoServiceListSerializer
    filter_backends = (DjangoFilterBackend, SearchFilter, OrderingFilter)
    filterset_class = AutoServiceFilter
    search_fields = ("name", "address", "description")
    ordering_fields = ("created_at",)

    @extend_schema(
        operation_id="list_auto_services",
        summary="List Auto Services",
        description="Retrieve a paginated list of active auto services with filtering, searching, and ordering options.",
        tags=["Auto Service Management"],
    )
    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        # Handle paginated response format
        if hasattr(response, "data") and isinstance(response.data, dict):
            # If it's already paginated, wrap the results in a "data" field
            if "results" in response.data:
                response.data["data"] = response.data.pop("results")
            else:
                # If it's not paginated, wrap the entire response
                response.data = {"data": response.data}
        return response

    # def get_queryset(self):
    #     qs = AutoService.objects.filter(is_active=True, status="enabled")
    #
    #     lat = self.request.query_params.get("lat")
    #     lon = self.request.query_params.get("lon")
    #     radius = int(self.request.query_params.get("radius", 5000))
    #     limit = int(self.request.query_params.get("limit", 10))
    #     category_id = self.request.query_params.get("category")
    #
    #     if category_id:
    #         qs = qs.filter(category_id=category_id)
    #
    #     if lat and lon:
    #         try:
    #             user_location = Point(float(lon), float(lat), srid=4326)
    #             qs = (
    #                 qs.annotate(distance=Distance("location", user_location))
    #                 .filter(distance__lte=radius)
    #                 .order_by("distance")[:limit]
    #             )
    #         except ValueError:
    #             pass  # noto'g'ri lat/lon bo'lsa oddiy queryset qaytadi
    #
    #     return qs
    def get_queryset(self):
        qs = AutoService.objects.filter(is_active=True, status="enabled")

        lat = self.request.query_params.get("lat")
        lon = self.request.query_params.get("lon")
        radius = self.request.query_params.get("radius")  # optional qildik
        limit = int(self.request.query_params.get("limit", 10))
        category_id = self.request.query_params.get("category")

        if category_id:
            qs = qs.filter(category_id=category_id)

        if lat and lon:
            try:
                user_location = Point(float(lon), float(lat), srid=4326)
                qs = qs.annotate(distance=Distance("location", user_location)).order_by("distance")

                # radius bo'lsa filter qiladi, bo'lmasa faqat sort
                if radius:
                    qs = qs.filter(distance__lte=int(radius))

                # limit berilgan bo'lsa cheklaymiz
                if limit:
                    qs = qs[:limit]

            except ValueError:
                pass  # noto‘g‘ri lat/lon bo‘lsa oddiy queryset qaytaradi

        return qs


class AutoServiceCreateView(generics.CreateAPIView):
    serializer_class = AutoServiceCreateSerializer
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(
        operation_id="create_auto_service",
        summary="Create Auto Service",
        description="Create a new auto service. The authenticated user will be set as the owner.",
        tags=["Auto Service Management"],
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        # Get the created instance and serialize it with all fields
        instance = serializer.instance
        response_serializer = AutoServiceSerializer(instance)

        return Response({"data": response_serializer.data}, status=status.HTTP_201_CREATED)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class AutoServiceDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = AutoService.objects.all()
    serializer_class = AutoServiceDetailSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)

    @extend_schema(
        operation_id="get_auto_service",
        summary="Get Auto Service Details",
        description="Retrieve details of a specific auto service by ID.",
        tags=["Auto Service Management"],
    )
    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        if hasattr(response, "data"):
            response.data = {"data": response.data}
        return response

    @extend_schema(exclude=True)
    def put(self, request, *args, **kwargs):
        response = super().put(request, *args, **kwargs)
        if hasattr(response, "data"):
            response.data = {"data": response.data}
        return response

    @extend_schema(
        operation_id="partial_update_auto_service",
        summary="Partially Update Auto Service",
        description="Partially update auto service information. Only the owner can update.",
        tags=["Auto Service Management"],
    )
    def patch(self, request, *args, **kwargs):
        response = super().patch(request, *args, **kwargs)
        if hasattr(response, "data"):
            response.data = {"data": response.data}
        return response

    @extend_schema(
        operation_id="delete_auto_service",
        summary="Delete Auto Service",
        description="Delete an auto service. Only the owner can delete.",
        tags=["Auto Service Management"],
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)

    def perform_update(self, serializer):
        # optionally restrict to owner
        instance = self.get_object()
        if instance.owner != self.request.user:
            raise PermissionDenied("Only owner can edit")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.owner != self.request.user:
            raise PermissionDenied("Only owner can delete")
        instance.delete()


@extend_schema(
    operation_id="get_nearest_services",
    summary="Get Nearest Auto Services",
    description="Find auto services near a specific location with optional radius, limit, and category filtering. Results are ordered by distance from the provided coordinates.",
    parameters=[
        OpenApiParameter(name="lat", type=float, required=True, description="Latitude coordinate"),
        OpenApiParameter(name="lon", type=float, required=True, description="Longitude coordinate"),
        OpenApiParameter(
            name="radius",
            type=int,
            required=False,
            description="Search radius in meters (default=5000)",
        ),
        OpenApiParameter(
            name="page",
            type=int,
            required=False,
            description="Page number (default=1)",
        ),
        OpenApiParameter(
            name="page_size",
            type=int,
            required=False,
            description="Number of results per page (default=20, max=100)",
        ),
        OpenApiParameter(
            name="category", type=int, required=False, description="Filter by category ID"
        ),
    ],
    responses={
        200: {
            "description": "List of nearest auto services",
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "count": {
                                "type": "integer",
                                "description": "Total number of services found",
                            },
                            "next": {
                                "type": "string",
                                "nullable": True,
                                "description": "URL for next page",
                            },
                            "previous": {
                                "type": "string",
                                "nullable": True,
                                "description": "URL for previous page",
                            },
                            "results": {
                                "type": "array",
                                "items": {"type": "object"},
                                "description": "List of nearest auto services",
                            },
                            "radius": {
                                "type": "integer",
                                "description": "Search radius used in meters",
                            },
                            "location": {
                                "type": "object",
                                "properties": {
                                    "lat": {"type": "number", "description": "Search latitude"},
                                    "lon": {"type": "number", "description": "Search longitude"},
                                },
                                "description": "Search location coordinates",
                            },
                        },
                    }
                }
            },
        },
        400: {"description": "Bad request - Invalid parameters"},
    },
    tags=["Auto Service Management"],
)
@api_view(["GET"])
def nearest_services(request):
    try:
        lat = float(request.query_params.get("lat"))
        lon = float(request.query_params.get("lon"))
    except (TypeError, ValueError):
        return Response(
            {"detail": "lat and lon parameters are required and must be valid numbers"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        radius = int(request.query_params.get("radius", 5000))
        page_size = int(request.query_params.get("page_size", 20))
        page = int(request.query_params.get("page", 1))
        category_id = request.query_params.get("category")

        if radius <= 0:
            return Response(
                {"detail": "radius must be a positive number"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if page_size <= 0 or page_size > 100:
            return Response(
                {"detail": "page_size must be between 1 and 100"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if page <= 0:
            return Response(
                {"detail": "page must be a positive number"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if category_id:
            category_id = int(category_id)
            if category_id <= 0:
                return Response(
                    {"detail": "category ID must be a positive number"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
    except (TypeError, ValueError):
        return Response(
            {
                "detail": "Invalid parameter values.",
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    from django.db import connection

    base_query = """
        SELECT
            av.*,
            ST_Distance(
                av.location::geography,
                ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography
            ) as distance
        FROM avto_service_autoservice av
        WHERE av.is_active = true AND av.status = 'enabled'
    """

    params = [lon, lat]

    if category_id:
        base_query += " AND av.category_id = %s"
        params.append(category_id)

    base_query += """
        AND ST_DWithin(
            av.location::geography,
            ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
            %s
        )
        ORDER BY distance
    """

    params.extend([lon, lat, radius])

    with connection.cursor() as cursor:
        cursor.execute(base_query, params)
        columns = [col[0] for col in cursor.description]
        all_results = [dict(zip(columns, row)) for row in cursor.fetchall()]

    # Calculate pagination
    total_count = len(all_results)
    start_index = (page - 1) * page_size
    end_index = start_index + page_size
    paginated_results = all_results[start_index:end_index]

    service_ids = [row["id"] for row in paginated_results]
    services = AutoService.objects.filter(id__in=service_ids, status="enabled").select_related(
        "category", "owner"
    )

    distance_map = {row["id"]: row["distance"] for row in paginated_results}

    for service in services:
        service.distance = distance_map.get(service.id)

    services = sorted(services, key=lambda x: distance_map.get(x.id, float("inf")))

    serializer = AutoServiceListSerializer(services, many=True)

    # Calculate pagination info
    total_pages = (total_count + page_size - 1) // page_size
    has_next = page < total_pages
    has_previous = page > 1

    return Response(
        {
            "count": total_count,
            "next": f"?lat={lat}&lon={lon}&radius={radius}&page={page + 1}&page_size={page_size}"
            + (f"&category={category_id}" if category_id else "")
            if has_next
            else None,
            "previous": f"?lat={lat}&lon={lon}&radius={radius}&page={page - 1}&page_size={page_size}"
            + (f"&category={category_id}" if category_id else "")
            if has_previous
            else None,
            "results": serializer.data,
            "radius": radius,
            "location": {"lat": lat, "lon": lon},
        }
    )


class CashPaymentCreateView(generics.CreateAPIView):
    serializer_class = CashPaymentSerializer
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(
        operation_id="create_cash_payment",
        summary="Record Cash Payment",
        description="Record a cash payment received for a service. Only the service owner can record payments.",
        tags=["Payment"],
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

    def perform_create(self, serializer):
        # ensure owner of service matches
        service = serializer.validated_data["service"]
        if service.owner != self.request.user:
            raise PermissionDenied("Only owner can record payments")
        serializer.save()


# Review Management Views
class ReviewCategoryListView(generics.ListAPIView):
    """List all active review categories"""

    queryset = ReviewCategory.objects.filter(is_active=True)
    serializer_class = ReviewCategorySerializer
    permission_classes = (permissions.AllowAny,)

    @extend_schema(
        operation_id="list_review_categories",
        summary="List Review Categories",
        description="Retrieve all active review categories for creating reviews.",
        tags=["Review Management"],
    )
    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        return Response({"data": response.data})


class ReviewListView(generics.ListAPIView):
    """List reviews for a specific service"""

    serializer_class = ReviewListSerializer
    permission_classes = (permissions.AllowAny,)
    filter_backends = (DjangoFilterBackend, OrderingFilter)
    ordering_fields = ("created_at", "overall_rating")
    ordering = ("-created_at",)

    def get_queryset(self):
        service_id = self.kwargs.get("service_id")
        return (
            Review.objects.filter(service_id=service_id, is_public=True, is_flagged=False)
            .select_related("user", "service")
            .prefetch_related("likes", "responses")
        )

    @extend_schema(
        operation_id="list_service_reviews",
        summary="List Service Reviews",
        description="Retrieve all public reviews for a specific auto service.",
        tags=["Review Management"],
    )
    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        return Response({"data": response.data})


class ReviewCreateView(generics.CreateAPIView):
    """Create a new review"""

    serializer_class = ReviewCreateSerializer
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(
        operation_id="create_review",
        summary="Create Review",
        description="Create a new review for an auto service. Users can only create one review per service.",
        tags=["Review Management"],
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        # Return the created review with full details
        instance = serializer.instance
        response_serializer = ReviewSerializer(instance, context={"request": request})
        return Response({"data": response_serializer.data}, status=status.HTTP_201_CREATED)


class ReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a review"""

    serializer_class = ReviewSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)

    def get_queryset(self):
        return Review.objects.filter(is_public=True, is_flagged=False).select_related(
            "user", "service"
        )

    @extend_schema(
        operation_id="get_review",
        summary="Get Review Details",
        description="Retrieve details of a specific review.",
        tags=["Review Management"],
    )
    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        return Response({"data": response.data})

    @extend_schema(
        operation_id="update_review",
        summary="Update Review",
        description="Update a review. Only the author can update their review.",
        tags=["Review Management"],
    )
    def patch(self, request, *args, **kwargs):
        response = super().patch(request, *args, **kwargs)
        return Response({"data": response.data})

    @extend_schema(exclude=True)
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @extend_schema(
        operation_id="delete_review",
        summary="Delete Review",
        description="Delete a review. Only the author can delete their review.",
        tags=["Review Management"],
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.user != self.request.user:
            raise PermissionDenied("Only the author can update this review")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.user != self.request.user:
            raise PermissionDenied("Only the author can delete this review")
        instance.delete()


class ReviewResponseCreateView(generics.CreateAPIView):
    """Create a response to a review (service owner only)"""

    serializer_class = ReviewResponseSerializer
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(
        operation_id="create_review_response",
        summary="Respond to Review",
        description="Create a response to a review. Only the service owner can respond to reviews.",
        tags=["Review Management"],
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        response_serializer = ReviewResponseSerializer(serializer.instance)
        return Response({"data": response_serializer.data}, status=status.HTTP_201_CREATED)

    def perform_create(self, serializer):
        review = serializer.validated_data["review"]
        if review.service.owner != self.request.user:
            raise PermissionDenied("Only the service owner can respond to reviews")
        serializer.save(owner=self.request.user)


class ReviewLikeView(generics.GenericAPIView):
    """Like or unlike a review"""

    serializer_class = ReviewLikeSerializer
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(
        operation_id="toggle_review_like",
        summary="Toggle Review Like/Unlike",
        description="Like or unlike a review. If already liked, it will unlike. If not liked, it will like. Use query parameter 'review_id' to specify the review.",
        parameters=[
            OpenApiParameter(
                name="review_id",
                type=int,
                location=OpenApiParameter.QUERY,
                required=True,
                description="ID of the review to like/unlike",
            ),
            OpenApiParameter(
                name="is_like",
                type=bool,
                location=OpenApiParameter.QUERY,
                required=False,
                description="True to like, False to dislike. If not provided, defaults to True (like)",
            ),
        ],
        tags=["Review Management"],
    )
    def get(self, request, *args, **kwargs):
        review_id = request.query_params.get("review_id")
        is_like = request.query_params.get("is_like", "true").lower() == "true"

        if not review_id:
            return Response(
                {"detail": "review_id query parameter is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            review_id = int(review_id)
        except ValueError:
            return Response(
                {"detail": "review_id must be a valid integer"}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            review = Review.objects.get(id=review_id, is_public=True, is_flagged=False)
        except Review.DoesNotExist:
            return Response({"detail": "Review not found"}, status=status.HTTP_404_NOT_FOUND)

        try:
            like_obj = ReviewLike.objects.get(review=review, user=request.user)
            if like_obj.is_like == is_like:
                like_obj.delete()
                return Response(
                    {"data": {"action": "removed", "is_like": None}}, status=status.HTTP_200_OK
                )
            else:
                like_obj.is_like = is_like
                like_obj.save()
                action = "liked" if is_like else "disliked"

        except ReviewLike.DoesNotExist:
            like_obj = ReviewLike.objects.create(review=review, user=request.user, is_like=is_like)
            action = "liked" if is_like else "disliked"

        serializer = ReviewLikeSerializer(like_obj)
        return Response(
            {"data": {"action": action, "is_like": is_like, "like_data": serializer.data}},
            status=status.HTTP_200_OK,
        )


class ServiceImageView(APIView):
    """Upload and delete images for a service"""

    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_service(self, service_id):
        try:
            return AutoService.objects.get(id=service_id)
        except AutoService.DoesNotExist:
            return None

    def get_image(self, image_id):
        try:
            return ServiceImage.objects.get(id=image_id)
        except ServiceImage.DoesNotExist:
            return None

    @extend_schema(
        operation_id="upload_service_image",
        summary="Upload Service Image",
        description="Upload an image for a specific auto service. Only the service owner can upload images.",
        methods=["POST"],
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
            201: ServiceImageSerializer,
            400: {"description": "Bad request - Invalid image file or service not found"},
            401: {"description": "Unauthorized - Authentication required"},
            403: {"description": "Forbidden - Only service owner can upload images"},
            404: {"description": "Service not found"},
        },
        tags=["Service Image Management"],
    )
    def post(self, request, service_id, *args, **kwargs):
        service = self.get_service(service_id)
        if not service:
            return Response({"detail": "Service not found"}, status=status.HTTP_404_NOT_FOUND)

        if service.owner != request.user:
            return Response(
                {"detail": "Only the service owner can upload images"},
                status=status.HTTP_403_FORBIDDEN,
            )

        if "image" not in request.FILES:
            return Response(
                {"detail": "No image file provided"}, status=status.HTTP_400_BAD_REQUEST
            )

        image_file = request.FILES["image"]

        if image_file.size > 10 * 1024 * 1024:
            return Response(
                {"detail": "Image file too large. Maximum size is 10MB."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        service_image = ServiceImage.objects.create(service=service, image=image_file)

        serializer = ServiceImageSerializer(service_image)
        return Response({"data": serializer.data}, status=status.HTTP_201_CREATED)

    @extend_schema(
        operation_id="delete_service_image",
        summary="Delete Service Image",
        description="Delete a specific service image. Only the service owner can delete images.",
        responses={
            200: {"description": "Image deleted successfully"},
            401: {"description": "Unauthorized - Authentication required"},
            403: {"description": "Forbidden - Only service owner can delete images"},
            404: {"description": "Image not found"},
        },
        tags=["Service Image Management"],
    )
    def delete(self, request, image_id, *args, **kwargs):
        service_image = self.get_image(image_id)
        if not service_image:
            return Response({"detail": "Image not found"}, status=status.HTTP_404_NOT_FOUND)

        if service_image.service.owner != request.user:
            return Response(
                {"detail": "Only the service owner can delete images"},
                status=status.HTTP_403_FORBIDDEN,
            )

        if service_image.image:
            service_image.image.delete(save=False)

        service_image.delete()

        return Response({"detail": "Image deleted successfully"}, status=status.HTTP_200_OK)


class MyServicesView(generics.ListAPIView):
    """Get services owned by the authenticated user"""

    serializer_class = AutoServiceListSerializer
    permission_classes = (permissions.IsAuthenticated,)
    filter_backends = (DjangoFilterBackend, SearchFilter, OrderingFilter)
    filterset_class = AutoServiceFilter
    search_fields = ("name", "address", "description")
    ordering_fields = ("created_at", "name")
    ordering = ("-created_at",)

    def get_queryset(self):
        return (
            AutoService.objects.filter(owner=self.request.user)
            .select_related("category", "owner")
            .prefetch_related("images")
        )

    @extend_schema(
        operation_id="get_my_services",
        summary="Get My Services",
        description="Retrieve all auto services owned by the authenticated user with filtering, searching, and ordering options.",
        tags=["Auto Service Management"],
    )
    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        # Handle paginated response format
        if hasattr(response, "data") and isinstance(response.data, dict):
            # If it's already paginated, wrap the results in a "data" field
            if "results" in response.data:
                response.data["data"] = response.data.pop("results")
            else:
                # If it's not paginated, wrap the entire response
                response.data = {"data": response.data}
        return response


class ServiceRatingStatsSerializer(serializers.Serializer):
    service_id = serializers.IntegerField()
    average_rating = serializers.FloatField()
    total_reviews = serializers.IntegerField()
    rating_breakdown = serializers.DictField()
    detailed_ratings = serializers.DictField()


@extend_schema(
    operation_id="get_service_rating_stats",
    summary="Get Service Rating Statistics",
    description="Get detailed rating statistics for a specific auto service including average ratings, breakdown, and detailed aspect ratings.",
    tags=["Review Management"],
    responses={200: ServiceRatingStatsSerializer},
)
@api_view(["GET"])
def service_rating_stats(request, service_id):
    """Get detailed rating statistics for a service"""
    try:
        service = AutoService.objects.get(id=service_id)
    except AutoService.DoesNotExist:
        return Response({"detail": "Service not found"}, status=status.HTTP_404_NOT_FOUND)

    stats = {
        "service_id": service.id,
        "average_rating": service.get_average_rating(),
        "total_reviews": service.get_review_count(),
        "rating_breakdown": service.get_rating_breakdown(),
        "detailed_ratings": service.get_detailed_ratings(),
    }

    return Response(stats)
