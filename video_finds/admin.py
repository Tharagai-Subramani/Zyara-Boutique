from django.contrib import admin
from .models import VideoFind


@admin.register(VideoFind)
class VideoFindAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "is_active",
        "created_at",
    )

    list_filter = ("category", "is_active")

    search_fields = ("title", "description")

    filter_horizontal = ("products",)