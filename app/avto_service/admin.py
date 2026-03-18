from django.contrib.gis import admin
from django.utils.html import format_html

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
from .forms import AutoServiceForm


class ServiceImageInline(admin.TabularInline):
    model = ServiceImage
    extra = 1
    fields = ("image", "image_preview", "is_active")
    readonly_fields = ("created_at", "image_preview")

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="75" height="75" style="object-fit: cover;" />',
                obj.image.url,
            )
        return "-"

    image_preview.short_description = "Preview"


class ExtraServiceInline(admin.TabularInline):
    model = ExtraService
    extra = 1
    fields = ["name"]


@admin.register(AutoService)
class AutoServiceAdmin(admin.GeoModelAdmin):
    form = AutoServiceForm
    list_display = (
        "id",
        "name",
        "owner",
        "category",
        "status",
        "is_active",
        "get_average_rating",
        "get_review_count",
    )
    search_fields = ("name", "address")
    list_filter = ("category", "status", "is_active")
    readonly_fields = (
        "get_average_rating",
        "get_rating_breakdown",
        "get_detailed_ratings",
        "get_review_count",
        "get_verified_review_count",
    )
    inlines = [ServiceImageInline, ExtraServiceInline]
    
    fieldsets = (
        (None, {"fields": ("name", "description", "address", "phone_number", "owner", "category")}),
        ("Working Hours", {"fields": ("start_time", "end_time", "working_days")}),
        ("Location & Status", {"fields": ("location", "status", "is_active")}),
        (
            "Rating Statistics",
            {
                "fields": (
                    "get_average_rating",
                    "get_rating_breakdown",
                    "get_detailed_ratings",
                    "get_review_count",
                    "get_verified_review_count",
                ),
                "classes": ("collapse",),
            },
        ),
    )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(CashPayment)
class CashPaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "service", "amount", "paid_at")


@admin.register(ServiceImage)
class ServiceImageAdmin(admin.ModelAdmin):
    list_display = ("id", "service", "image_preview", "created_at", "is_active")
    list_filter = ("is_active", "created_at", "service")
    search_fields = ("service__name",)
    readonly_fields = ("created_at", "image_preview")

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="75" height="75" style="object-fit: cover;" />',
                obj.image.url,
            )
        return "-"

    image_preview.short_description = "Preview"


@admin.register(ReviewCategory)
class ReviewCategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("name", "description")
    prepopulated_fields = {"name": ("name",)}


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "service",
        "user",
        "overall_rating",
        "is_verified",
        "is_public",
        "is_flagged",
        "created_at",
    )
    list_filter = ("overall_rating", "is_verified", "is_public", "is_flagged", "created_at")
    search_fields = ("service__name", "user__full_name", "title", "comment")
    readonly_fields = ("created_at", "updated_at", "average_detailed_rating")
    fieldsets = (
        (None, {"fields": ("service", "user", "title", "comment")}),
        (
            "Ratings",
            {
                "fields": (
                    "overall_rating",
                    "quality_rating",
                    "price_rating",
                    "location_rating",
                    "staff_rating",
                    "average_detailed_rating",
                )
            },
        ),
        ("Review Categories", {"fields": ("review_categories",)}),
        (
            "Status & Verification",
            {"fields": ("is_verified", "is_public", "is_flagged", "flagged_reason")},
        ),
        ("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )
    filter_horizontal = ("review_categories",)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("service", "user")


@admin.register(ReviewResponse)
class ReviewResponseAdmin(admin.ModelAdmin):
    list_display = ("id", "review", "owner", "created_at")
    list_filter = ("created_at",)
    search_fields = ("review__title", "owner__full_name", "response_text")
    readonly_fields = ("created_at", "updated_at")

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("review", "owner")


@admin.register(ReviewLike)
class ReviewLikeAdmin(admin.ModelAdmin):
    list_display = ("id", "review", "user", "is_like", "created_at")
    list_filter = ("is_like", "created_at")
    search_fields = ("review__title", "user__full_name")
    readonly_fields = ("created_at",)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("review", "user")
