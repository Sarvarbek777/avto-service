from django.contrib import admin
from django.utils.html import format_html

from .models import (
    Shop,
    Category,
    Product,
    Attribute,
    AttributeValue,
    ProductVariant,
    ProductReservation,
    ProductImage,
)


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "phone", "address", "created_at"]
    list_filter = ["created_at", "updated_at"]
    search_fields = ["name", "owner__username", "phone", "address"]
    readonly_fields = ["created_at", "updated_at"]
    raw_id_fields = ["owner"]

    fieldsets = (
        ("Basic Information", {"fields": ("owner", "name", "phone", "address")}),
        ("Description", {"fields": ("description",), "classes": ("collapse",)}),
        ("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    search_fields = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ["image", "is_active", "created_at"]
    readonly_fields = ["created_at"]


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = ["sku", "price", "stock", "attributes"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "shop",
        "category",
        "brand",
        "year",
        "original_price",
        "discount_price",
        "in_stock",
        "quantity",
        "created_at",
    ]
    list_filter = ["shop", "category", "brand", "year", "in_stock", "created_at", "updated_at"]
    search_fields = ["name", "shop__name", "category__name", "brand", "model", "description"]
    readonly_fields = ["created_at", "updated_at"]
    raw_id_fields = ["shop"]
    inlines = [ProductImageInline, ProductVariantInline]

    fieldsets = (
        ("Basic Information", {"fields": ("shop", "category", "name", "brand", "model", "year")}),
        (
            "Description",
            {"fields": ("description", "features", "advantages"), "classes": ("collapse",)},
        ),
        (
            "Pricing & Stock",
            {"fields": ("original_price", "discount_price", "in_stock", "quantity")},
        ),
        ("Details", {"fields": ("color", "warranty", "compatibility"), "classes": ("collapse",)}),
        ("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(Attribute)
class AttributeAdmin(admin.ModelAdmin):
    list_display = ["name", "values_count"]
    search_fields = ["name"]

    def values_count(self, obj):
        return obj.values.count()

    values_count.short_description = "Values Count"


@admin.register(AttributeValue)
class AttributeValueAdmin(admin.ModelAdmin):
    list_display = ["attribute", "value", "variants_count"]
    list_filter = ["attribute"]
    search_fields = ["attribute__name", "value"]

    def variants_count(self, obj):
        return obj.variants.count()

    variants_count.short_description = "Variants Count"


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = [
        "product",
        "sku",
        "price",
        "stock",
        "attributes_display",
        "created_at",
    ]
    list_filter = ["created_at", "product__shop", "product__category"]
    search_fields = ["sku", "product__name"]
    filter_horizontal = ["attributes"]

    def attributes_display(self, obj):
        attrs = obj.attributes.all()
        if attrs:
            return ", ".join([str(attr) for attr in attrs])
        return "-"

    attributes_display.short_description = "Attributes"


@admin.register(ProductReservation)
class ProductReservationAdmin(admin.ModelAdmin):
    list_display = ["product", "client", "status", "created_at"]
    list_filter = ["status", "created_at", "product__shop"]
    search_fields = [
        "product__name",
        "client__username",
        "client__first_name",
        "client__last_name",
    ]
    readonly_fields = ["created_at"]
    raw_id_fields = ["product", "client"]

    fieldsets = (
        ("Reservation Details", {"fields": ("product", "client", "status")}),
        ("Timestamps", {"fields": ("created_at",), "classes": ("collapse",)}),
    )


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ["product", "image_preview", "is_active", "created_at"]
    list_filter = ["is_active", "created_at", "product__shop"]
    search_fields = ["product__name"]
    readonly_fields = ["created_at", "image_preview"]
    raw_id_fields = ["product"]

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="75" height="75" style="object-fit: cover;" />',
                obj.image.url,
            )
        return "-"

    image_preview.short_description = "Preview"
