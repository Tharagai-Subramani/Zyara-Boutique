from django.contrib import admin
from .models import Category, Product, ProductImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "parent", "slug")
    list_filter = ("department", "parent")
    search_fields = ("name",)



@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "sku",
        "department",
        "category",
        "price",
        "discount_price",
        "stock",
        "is_featured",
        "is_bestseller",
        "is_available",
    )

    list_filter = (
        "department",
        "category",
        "fabric",
        "color",
        "is_featured",
        "is_bestseller",
        "is_available",
    )

    search_fields = ("name", "sku", "description")

    list_editable = (
        "price",
        "stock",
        "is_featured",
        "is_bestseller",
        "is_available",
    )

    ordering = ("-created_at",)

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("Basic Information", {
            "fields": ("name", "sku", "department", "category", "description")
        }),

        ("Pricing", {
            "fields": ("price", "discount_price")
        }),

        ("Product Details", {
            "fields": (
                "image",
                "fabric",
                "color",
                "available_sizes",
                "specifications",
            )
        }),

        ("Inventory", {
            "fields": ("stock", "is_available")
        }),

        ("Product Promotion", {
            "fields": ("rating", "is_featured", "is_bestseller")
        }),

        ("Timestamps", {
            "fields": ("created_at", "updated_at")
        }),
    )