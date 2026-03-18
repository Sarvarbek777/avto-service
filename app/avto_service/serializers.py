from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from drf_spectacular.utils import extend_schema_field
from .models import (
    AutoService,
    Category,
    CashPayment,
    ExtraService,
    Review,
    ReviewCategory,
    ReviewResponse,
    ReviewLike,
    ServiceImage,
)
from typing import Dict, Any, Optional


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class ServiceImageSerializer(serializers.ModelSerializer):
    @extend_schema_field(serializers.URLField())
    def image_url(self, obj) -> str:
        if obj.image:
            return obj.image.url
        return None

    class Meta:
        model = ServiceImage
        fields = ("id", "image", "image_url", "created_at", "is_active")
        read_only_fields = ("id", "image_url", "created_at")


class ExtraServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExtraService
        fields = ("id", "name")


class AutoServiceSerializer(GeoFeatureModelSerializer):
    category = CategorySerializer(read_only=True)
    owner = serializers.ReadOnlyField(source="owner.full_name")  # ✅

    # Images
    images = ServiceImageSerializer(many=True, read_only=True)
    extra_services = ExtraServiceSerializer(many=True)

    # Owner information
    telegram = serializers.SerializerMethodField()

    # Rating information
    average_rating = serializers.SerializerMethodField()
    rating_breakdown = serializers.SerializerMethodField()
    detailed_ratings = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()
    verified_review_count = serializers.SerializerMethodField()
    lat = serializers.SerializerMethodField()
    lon = serializers.SerializerMethodField()

    # category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source="category", write_only=True, required=False
    )

    # Custom field for working_days to handle list serialization
    working_days = serializers.ListField(
        child=serializers.IntegerField(), required=False, allow_empty=True
    )

    class Meta:
        model = AutoService
        geo_field = "location"
        fields = (
            "id",
            "name",
            "description",
            "address",
            "phone_number",
            "start_time",
            "end_time",
            "working_days",
            "category",
            "category_id",
            "lat",
            "lon",
            "owner",
            "telegram",
            "status",
            "is_active",
            "created_at",
            "images",
            "extra_services",
            "average_rating",
            "rating_breakdown",
            "detailed_ratings",
            "review_count",
            "verified_review_count",
        )

    def create(self, validated_data):
        # Convert working_days integers to strings before saving
        if "working_days" in validated_data:
            working_days = validated_data["working_days"]
            if isinstance(working_days, list):
                # Convert all items to strings
                validated_data["working_days"] = [str(item) for item in working_days]
        return super().create(validated_data)

    def update(self, instance, validated_data):
        # Convert working_days integers to strings before saving
        if "working_days" in validated_data:
            working_days = validated_data["working_days"]
            if isinstance(working_days, list):
                # Convert all items to strings
                validated_data["working_days"] = [str(item) for item in working_days]
        return super().update(instance, validated_data)

    @extend_schema_field(serializers.FloatField())
    def get_average_rating(self, obj) -> Optional[float]:
        return obj.get_average_rating()

    @extend_schema_field(serializers.DictField())
    def get_rating_breakdown(self, obj) -> Dict[str, Any]:
        return obj.get_rating_breakdown()

    @extend_schema_field(serializers.DictField())
    def get_detailed_ratings(self, obj) -> Dict[str, Any]:
        return obj.get_detailed_ratings()

    @extend_schema_field(serializers.IntegerField())
    def get_review_count(self, obj) -> int:
        return obj.get_review_count()

    @extend_schema_field(serializers.IntegerField())
    def get_verified_review_count(self, obj) -> int:
        return obj.get_verified_review_count()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if "working_days" in data and data["working_days"]:
            converted_days = []
            for day in data["working_days"]:
                if isinstance(day, str) and day.isdigit():
                    converted_days.append(int(day))
                elif isinstance(day, int):
                    converted_days.append(day)
            data["working_days"] = converted_days

        return data

    @extend_schema_field(serializers.FloatField(allow_null=True))
    def get_lat(self, obj):
        """Get latitude from location field"""
        if obj.location and hasattr(obj.location, "y"):
            return round(obj.location.y, 6)
        return None

    @extend_schema_field(serializers.FloatField(allow_null=True))
    def get_lon(self, obj):
        """Get longitude from location field"""
        if obj.location and hasattr(obj.location, "x"):
            return round(obj.location.x, 6)
        return None

    def get_telegram(self, obj) -> Optional[str]:
        if obj.owner.telegram:
            return obj.owner.telegram
        return None


class AutoServiceDetailSerializer(serializers.ModelSerializer):
    """Regular serializer for detail view without GeoJSON format"""

    category = CategorySerializer(read_only=True)
    owner = serializers.ReadOnlyField(source="owner.full_name")
    telegram = serializers.SerializerMethodField()
    lat = serializers.SerializerMethodField()
    lon = serializers.SerializerMethodField()

    # Images
    images = ServiceImageSerializer(many=True, read_only=True)
    extra_services = ExtraServiceSerializer(many=True)

    # Rating information
    average_rating = serializers.SerializerMethodField()
    rating_breakdown = serializers.SerializerMethodField()
    detailed_ratings = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()
    verified_review_count = serializers.SerializerMethodField()

    # Custom field for working_days
    working_days = serializers.ListField(
        child=serializers.IntegerField(), required=False, allow_empty=True
    )

    class Meta:
        model = AutoService
        fields = (
            "id",
            "name",
            "description",
            "address",
            "phone_number",
            "start_time",
            "end_time",
            "working_days",
            "category",
            "lat",
            "lon",
            "owner",
            "telegram",
            "status",
            "is_active",
            "created_at",
            "images",
            "extra_services",
            "average_rating",
            "rating_breakdown",
            "detailed_ratings",
            "review_count",
            "verified_review_count",
        )

    @extend_schema_field(serializers.FloatField(allow_null=True))
    def get_lat(self, obj):
        """Get latitude from location field"""
        if obj.location and hasattr(obj.location, "y"):
            return round(obj.location.y, 6)
        return None

    @extend_schema_field(serializers.FloatField(allow_null=True))
    def get_lon(self, obj):
        """Get longitude from location field"""
        if obj.location and hasattr(obj.location, "x"):
            return round(obj.location.x, 6)
        return None

    def get_telegram(self, obj) -> Optional[str]:
        if obj.owner.telegram:
            return obj.owner.telegram
        return None

    @extend_schema_field(serializers.FloatField())
    def get_average_rating(self, obj) -> Optional[float]:
        return obj.get_average_rating()

    @extend_schema_field(serializers.DictField())
    def get_rating_breakdown(self, obj) -> Dict[str, Any]:
        return obj.get_rating_breakdown()

    @extend_schema_field(serializers.DictField())
    def get_detailed_ratings(self, obj) -> Dict[str, Any]:
        return obj.get_detailed_ratings()

    @extend_schema_field(serializers.IntegerField())
    def get_review_count(self, obj) -> int:
        return obj.get_review_count()

    @extend_schema_field(serializers.IntegerField())
    def get_verified_review_count(self, obj) -> int:
        return obj.get_verified_review_count()

    def to_representation(self, instance):
        # Convert working_days strings to integers when reading
        data = super().to_representation(instance)
        if "working_days" in data and data["working_days"]:
            # Convert string values back to integers for API response
            converted_days = []
            for day in data["working_days"]:
                if isinstance(day, str) and day.isdigit():
                    converted_days.append(int(day))
                elif isinstance(day, int):
                    converted_days.append(day)
            data["working_days"] = converted_days
        return data


class AutoServiceListSerializer(serializers.ModelSerializer):
    """Regular serializer for list views without GeoJSON format"""

    category = CategorySerializer(read_only=True)
    owner = serializers.ReadOnlyField(source="owner.full_name")
    telegram = serializers.SerializerMethodField()
    distance = serializers.SerializerMethodField()
    lat = serializers.SerializerMethodField()
    lon = serializers.SerializerMethodField()

    # Images
    images = ServiceImageSerializer(many=True, read_only=True)

    # Rating information
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()

    # Custom field for working_days
    working_days = serializers.ListField(
        child=serializers.IntegerField(), required=False, allow_empty=True
    )

    class Meta:
        model = AutoService
        fields = (
            "id",
            "name",
            "description",
            "address",
            "phone_number",
            "start_time",
            "end_time",
            "working_days",
            "category",
            "owner",
            "telegram",
            "status",
            "is_active",
            "created_at",
            "images",
            "distance",
            "lat",
            "lon",
            "average_rating",
            "review_count",
        )

    @extend_schema_field(serializers.FloatField(allow_null=True))
    def get_distance(self, obj):
        """Get distance in meters if available"""
        if hasattr(obj, "distance") and obj.distance is not None:
            return round(obj.distance, 2)
        return None

    @extend_schema_field(serializers.FloatField(allow_null=True))
    def get_lat(self, obj):
        """Get latitude from location field"""
        if obj.location and hasattr(obj.location, "y"):
            return round(obj.location.y, 6)
        return None

    @extend_schema_field(serializers.FloatField(allow_null=True))
    def get_lon(self, obj):
        """Get longitude from location field"""
        if obj.location and hasattr(obj.location, "x"):
            return round(obj.location.x, 6)
        return None

    def get_telegram(self, obj) -> Optional[str]:
        if obj.owner.telegram:
            return obj.owner.telegram
        return None

    @extend_schema_field(serializers.FloatField())
    def get_average_rating(self, obj) -> Optional[float]:
        return obj.get_average_rating()

    @extend_schema_field(serializers.IntegerField())
    def get_review_count(self, obj) -> int:
        return obj.get_review_count()

    def to_representation(self, instance):
        # Convert working_days strings to integers when reading
        data = super().to_representation(instance)
        if "working_days" in data and data["working_days"]:
            # Convert string values back to integers for API response
            converted_days = []
            for day in data["working_days"]:
                if isinstance(day, str) and day.isdigit():
                    converted_days.append(int(day))
                elif isinstance(day, int):
                    converted_days.append(day)
            data["working_days"] = converted_days
        return data


class AutoServiceCreateSerializer(serializers.ModelSerializer):
    # Custom field for working_days
    working_days = serializers.ListField(
        child=serializers.IntegerField(), required=False, allow_empty=True
    )

    # Custom fields for latitude and longitude
    lat = serializers.FloatField(write_only=True, required=True)
    lon = serializers.FloatField(write_only=True, required=True)

    class Meta:
        model = AutoService
        fields = (
            "name",
            "description",
            "address",
            "phone_number",
            "start_time",
            "end_time",
            "working_days",
            "category",
            "lat",
            "lon",
            "is_active",
        )

    def create(self, validated_data):
        # Convert working_days integers to strings before saving
        if "working_days" in validated_data:
            working_days = validated_data["working_days"]
            if isinstance(working_days, list):
                # Convert all items to strings
                validated_data["working_days"] = [str(item) for item in working_days]

        lat = validated_data.pop("lat")
        lon = validated_data.pop("lon")

        from django.contrib.gis.geos import Point

        validated_data["location"] = Point(float(lon), float(lat), srid=4326)

        return super().create(validated_data)


class CashPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CashPayment
        fields = ("id", "service", "amount", "paid_at", "note")


# Review-related serializers
class ReviewCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewCategory
        fields = ("id", "name", "description", "is_active")


class ReviewLikeSerializer(serializers.ModelSerializer):
    user_name = serializers.ReadOnlyField(source="user.full_name")

    class Meta:
        model = ReviewLike
        fields = ("id", "user", "user_name", "is_like", "created_at")
        read_only_fields = ("user", "created_at")


class ReviewResponseSerializer(serializers.ModelSerializer):
    owner_name = serializers.ReadOnlyField(source="owner.full_name")

    class Meta:
        model = ReviewResponse
        fields = (
            "id",
            "review",
            "owner",
            "owner_name",
            "response_text",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("owner", "created_at", "updated_at")


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.ReadOnlyField(source="user.full_name")
    service_name = serializers.ReadOnlyField(source="service.name")
    average_detailed_rating = serializers.ReadOnlyField()
    review_categories = ReviewCategorySerializer(many=True, read_only=True)
    review_category_ids = serializers.PrimaryKeyRelatedField(
        queryset=ReviewCategory.objects.filter(is_active=True),
        many=True,
        source="review_categories",
        write_only=True,
        required=False,
    )
    responses = ReviewResponseSerializer(many=True, read_only=True)
    likes_count = serializers.SerializerMethodField()
    dislikes_count = serializers.SerializerMethodField()
    user_like = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = (
            "id",
            "service",
            "service_name",
            "user",
            "user_name",
            "title",
            "comment",
            "overall_rating",
            "quality_rating",
            "price_rating",
            "location_rating",
            "staff_rating",
            "is_verified",
            "is_public",
            "is_flagged",
            "flagged_reason",
            "review_categories",
            "review_category_ids",
            "responses",
            "average_detailed_rating",
            "likes_count",
            "dislikes_count",
            "user_like",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("user", "is_flagged", "flagged_reason", "created_at", "updated_at")

    @extend_schema_field(serializers.IntegerField())
    def get_likes_count(self, obj) -> int:
        return obj.likes.filter(is_like=True).count()

    @extend_schema_field(serializers.IntegerField())
    def get_dislikes_count(self, obj) -> int:
        return obj.likes.filter(is_like=False).count()

    @extend_schema_field(serializers.BooleanField())
    def get_user_like(self, obj) -> Optional[bool]:
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            try:
                like = obj.likes.get(user=request.user)
                return like.is_like
            except ReviewLike.DoesNotExist:
                return None
        return None

    def create(self, validated_data):
        # Set the user from the request
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)


class ReviewCreateSerializer(serializers.ModelSerializer):
    """Simplified serializer for creating reviews"""

    review_category_ids = serializers.PrimaryKeyRelatedField(
        queryset=ReviewCategory.objects.filter(is_active=True),
        many=True,
        source="review_categories",
        write_only=True,
        required=False,
    )

    class Meta:
        model = Review
        fields = (
            "service",
            "title",
            "comment",
            "overall_rating",
            "quality_rating",
            "price_rating",
            "location_rating",
            "staff_rating",
            "is_verified",
            "review_category_ids",
        )

    def create(self, validated_data):
        # Set the user from the request
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)


class ReviewUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating reviews (only by the author)"""

    review_category_ids = serializers.PrimaryKeyRelatedField(
        queryset=ReviewCategory.objects.filter(is_active=True),
        many=True,
        source="review_categories",
        write_only=True,
        required=False,
    )

    class Meta:
        model = Review
        fields = (
            "title",
            "comment",
            "overall_rating",
            "quality_rating",
            "price_rating",
            "location_rating",
            "staff_rating",
            "is_verified",
            "review_category_ids",
        )


class ReviewListSerializer(serializers.ModelSerializer):
    """Simplified serializer for listing reviews"""

    user_name = serializers.ReadOnlyField(source="user.full_name")
    service_name = serializers.ReadOnlyField(source="service.name")
    average_detailed_rating = serializers.ReadOnlyField()
    likes_count = serializers.SerializerMethodField()
    dislikes_count = serializers.SerializerMethodField()
    user_like = serializers.SerializerMethodField()
    has_response = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = (
            "id",
            "service",
            "service_name",
            "user",
            "user_name",
            "title",
            "comment",
            "overall_rating",
            "quality_rating",
            "price_rating",
            "location_rating",
            "staff_rating",
            "is_verified",
            "average_detailed_rating",
            "likes_count",
            "dislikes_count",
            "user_like",
            "has_response",
            "created_at",
        )

    @extend_schema_field(serializers.FloatField())
    def average_detailed_rating(self, obj) -> Optional[float]:  # noqa: F811
        return obj.average_detailed_rating()

    @extend_schema_field(serializers.IntegerField())
    def get_likes_count(self, obj) -> int:
        return obj.likes.filter(is_like=True).count()

    @extend_schema_field(serializers.IntegerField())
    def get_dislikes_count(self, obj) -> int:
        return obj.likes.filter(is_like=False).count()

    @extend_schema_field(serializers.BooleanField())
    def get_user_like(self, obj) -> Optional[bool]:
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            try:
                like = obj.likes.get(user=request.user)
                return like.is_like
            except ReviewLike.DoesNotExist:
                return None
        return None

    @extend_schema_field(serializers.BooleanField())
    def get_has_response(self, obj) -> bool:
        return obj.responses.exists()
