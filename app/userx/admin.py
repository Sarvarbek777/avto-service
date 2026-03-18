from django.contrib import admin
from django.utils.html import format_html

from app.userx.models import Userx


@admin.register(Userx)
class UserxAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "full_name",
        "phone",
        "image_preview",
        "created_at",
        "is_superuser",
        "is_staff",
    )
    search_fields = ("full_name", "phone", "telegram")
    list_filter = ("created_at", "is_staff", "is_superuser")
    readonly_fields = [
        "created_at",
        "image_preview",
        "password",
        "last_login",
        "is_superuser",
    ]

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="75" height="75" style="object-fit: cover;" />',
                obj.image.url,
            )
        return "-"

    image_preview.short_description = "Preview"
