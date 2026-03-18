from django.contrib.gis.db.models import (
    Model,
    ForeignKey,
    TextField,
    CharField,
    SlugField,
    PointField,
    BooleanField,
    DateTimeField,
    DecimalField,
    CASCADE,
    SET_NULL,
    Index,
    TimeField,
    PositiveIntegerField,
    ManyToManyField,
    ImageField,
)
from multiselectfield import MultiSelectField
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg, Count

from app.userx.models import Userx


class Category(Model):
    name = CharField(max_length=120, unique=True)
    slug = SlugField(max_length=120, unique=True)

    def __str__(self):
        return self.name


class AutoService(Model):
    DAYS = [
        ("1", "Dushanba"),
        ("2", "Seshanba"),
        ("3", "Chorshanba"),
        ("4", "Payshanba"),
        ("5", "Juma"),
        ("6", "Shanba"),
        ("7", "Yakshanba"),
    ]

    STATUS_CHOICES = [
        ("pending", "Kutilmoqda"),
        ("enabled", "Faol"),
        ("disabled", "O'chirilgan"),
    ]

    owner = ForeignKey(Userx, on_delete=CASCADE, related_name="services")
    category = ForeignKey(Category, on_delete=SET_NULL, null=True, blank=True)
    name = CharField(max_length=255)
    description = TextField(blank=True)
    address = CharField(max_length=512, blank=True)

    phone_number = CharField(max_length=255, blank=True)
    start_time = TimeField(
        verbose_name="Ish boshlanish vaqti", null=True, blank=True, default="09:00"
    )
    end_time = TimeField(verbose_name="Ish tugash vaqti", null=True, blank=True, default="18:00")
    working_days = MultiSelectField(
        choices=DAYS,
        max_choices=7,
        max_length=20,
        default=["1", "2", "3", "4", "5"],
    )

    location = PointField(geography=True, srid=4326)
    status = CharField(
        max_length=20, choices=STATUS_CHOICES, default="pending", verbose_name="Xizmat holati"
    )
    is_active = BooleanField(default=True)
    created_at = DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            Index(fields=["name"]),
            Index(fields=["-created_at"]),
        ]

    def __str__(self):
        return self.name

    def get_average_rating(self):
        """Get average overall rating from reviews"""
        from .models import Review

        avg_rating = Review.objects.filter(
            service=self, is_public=True, is_flagged=False
        ).aggregate(avg_rating=Avg("overall_rating"))["avg_rating"]
        return round(avg_rating, 2) if avg_rating else 0

    def get_rating_breakdown(self):
        """Get rating distribution (1-5 stars count)"""
        from .models import Review

        breakdown = (
            Review.objects.filter(service=self, is_public=True, is_flagged=False)
            .values("overall_rating")
            .annotate(count=Count("overall_rating"))
        )

        # Initialize all ratings with 0
        rating_counts = {str(i): 0 for i in range(1, 6)}
        for item in breakdown:
            rating_counts[str(item["overall_rating"])] = item["count"]

        return rating_counts

    def get_detailed_ratings(self):
        """Get average ratings for different aspects"""
        from .models import Review

        detailed_ratings = Review.objects.filter(
            service=self, is_public=True, is_flagged=False
        ).aggregate(
            avg_quality=Avg("quality_rating"),
            avg_price=Avg("price_rating"),
            avg_location=Avg("location_rating"),
            avg_staff=Avg("staff_rating"),
        )

        return {
            "quality": round(detailed_ratings["avg_quality"], 2)
            if detailed_ratings["avg_quality"]
            else 0,
            "price": round(detailed_ratings["avg_price"], 2)
            if detailed_ratings["avg_price"]
            else 0,
            "location": round(detailed_ratings["avg_location"], 2)
            if detailed_ratings["avg_location"]
            else 0,
            "staff": round(detailed_ratings["avg_staff"], 2)
            if detailed_ratings["avg_staff"]
            else 0,
        }

    def get_review_count(self):
        """Get total number of public reviews"""
        from .models import Review

        return Review.objects.filter(service=self, is_public=True, is_flagged=False).count()

    def get_verified_review_count(self):
        """Get number of verified reviews"""
        from .models import Review

        return Review.objects.filter(
            service=self, is_public=True, is_flagged=False, is_verified=True
        ).count()


class ExtraService(Model):
    service = ForeignKey(AutoService, on_delete=CASCADE, related_name="extra_services")
    name = CharField(max_length=255)

    def __str__(self):
        return f"{self.service.name} - {self.name}"


class CashPayment(Model):
    service = ForeignKey(AutoService, on_delete=CASCADE, related_name="payments")
    amount = DecimalField(max_digits=10, decimal_places=2)
    paid_at = DateTimeField(auto_now_add=True)
    note = TextField(blank=True)

    def __str__(self):
        return f"{self.service.name} - {self.amount}"


class ReviewCategory(Model):
    """Categories for different aspects of service reviews"""

    name = CharField(max_length=100, unique=True)
    description = TextField(blank=True)
    is_active = BooleanField(default=True)
    created_at = DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Review Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Review(Model):
    """Detailed reviews for auto services"""

    RATING_CHOICES = [
        (1, "1 - Very Poor"),
        (2, "2 - Poor"),
        (3, "3 - Average"),
        (4, "4 - Good"),
        (5, "5 - Excellent"),
    ]

    service = ForeignKey(AutoService, on_delete=CASCADE, related_name="reviews")
    user = ForeignKey(Userx, on_delete=CASCADE, related_name="reviews")
    title = CharField(max_length=200)
    comment = TextField()
    overall_rating = PositiveIntegerField(
        choices=RATING_CHOICES, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )

    # Detailed ratings for different aspects
    quality_rating = PositiveIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Quality of service provided",
    )
    price_rating = PositiveIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Value for money",
    )
    location_rating = PositiveIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Convenience of location",
    )
    staff_rating = PositiveIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Staff friendliness and professionalism",
    )

    # Review metadata
    is_verified = BooleanField(default=False, help_text="Verified purchase/service")
    is_public = BooleanField(default=True)
    is_flagged = BooleanField(default=False, help_text="Flagged for moderation")
    flagged_reason = TextField(blank=True, help_text="Reason for flagging")

    # Timestamps
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)

    # Additional review categories (optional)
    review_categories = ManyToManyField(
        ReviewCategory, blank=True, help_text="Additional review aspects"
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            Index(fields=["service", "-created_at"]),
            Index(fields=["user", "-created_at"]),
            Index(fields=["overall_rating"]),
            Index(fields=["is_public", "is_flagged"]),
        ]
        # Ensure one review per user per service
        unique_together = ["service", "user"]

    def __str__(self):
        return f"{self.user.full_name} - {self.service.name} ({self.overall_rating}/5)"

    @property
    def average_detailed_rating(self):
        """Calculate average of detailed ratings"""
        ratings = [self.quality_rating, self.price_rating, self.location_rating, self.staff_rating]
        return sum(ratings) / len(ratings)

    def clean(self):
        """Validate review data"""
        # Check if user has used this service before (basic verification)
        if not self.is_verified:
            # You can add more sophisticated verification logic here
            pass


class ReviewResponse(Model):
    """Service owner's response to reviews"""

    review = ForeignKey(Review, on_delete=CASCADE, related_name="responses")
    owner = ForeignKey(Userx, on_delete=CASCADE, related_name="review_responses")
    response_text = TextField()
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        # Ensure one response per review
        unique_together = ["review", "owner"]

    def __str__(self):
        return f"Response to {self.review} by {self.owner.full_name}"


class ReviewLike(Model):
    """Users can like/dislike reviews"""

    review = ForeignKey(Review, on_delete=CASCADE, related_name="likes")
    user = ForeignKey(Userx, on_delete=CASCADE, related_name="review_likes")
    is_like = BooleanField(default=True)  # True for like, False for dislike
    created_at = DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["review", "user"]
        indexes = [
            Index(fields=["review", "is_like"]),
        ]

    def __str__(self):
        action = "liked" if self.is_like else "disliked"
        return f"{self.user.full_name} {action} {self.review}"


class ServiceImage(Model):
    """Images for auto services"""

    service = ForeignKey(AutoService, on_delete=CASCADE, related_name="images")
    image = ImageField(upload_to="service_images/%Y/%m/%d/")
    created_at = DateTimeField(auto_now_add=True)
    is_active = BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            Index(fields=["service", "-created_at"]),
            Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"{self.service.name} - Image {self.id}"

    @property
    def image_url(self):
        """Get the full URL for the image"""
        if self.image:
            return self.image.url
        return None
