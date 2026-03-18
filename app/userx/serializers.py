from rest_framework import serializers
from app.userx.models import Userx
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class UserxSerializer(serializers.ModelSerializer):
    class Meta:
        model = Userx
        fields = [
            "id",
            "full_name",
            "phone",
            "image",
            "telegram",
            "created_at",
            "update_at",
            "is_superuser",
        ]
        read_only_fields = ["id", "created_at", "update_at", "is_superuser"]


class UserxRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = Userx
        fields = ["id", "full_name", "phone", "password", "telegram"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        telegram = validated_data.get("telegram")

        if telegram:
            validated_data["telegram"] = self.format_telegram_url(telegram)

        user = Userx(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def format_telegram_url(self, telegram_input):
        if not telegram_input:
            return telegram_input

        username = telegram_input.lstrip("@")
        if username.startswith("https://t.me/"):
            username = username.replace("https://t.me/", "")

        return f"https://t.me/{username}"


class UserxImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Userx
        fields = ["id", "image"]


class UserxImageUploadSerializer(serializers.Serializer):
    image = serializers.ImageField(
        help_text="Upload an image file (JPG, PNG, GIF, etc.)",
        max_length=100,
        allow_empty_file=False,
    )

    def validate_image(self, value):
        # Check file size (max 5MB)
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("Image file too large. Maximum size is 5MB.")

        # Check file format
        allowed_formats = ["JPEG", "JPG", "PNG", "GIF", "WEBP"]
        if value.image.format not in allowed_formats:
            raise serializers.ValidationError(
                f"Unsupported image format. Allowed formats: {', '.join(allowed_formats)}"
            )

        return value


class UserxLoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["full_name"] = user.full_name
        token["phone"] = user.phone
        return token


class UserxLoginView(TokenObtainPairView):  # 👈 bu nom bilan bo‘lishi shart
    serializer_class = UserxLoginSerializer
