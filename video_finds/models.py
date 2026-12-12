
from django.db import models
from catalog.models import Product


class VideoFind(models.Model):

    CATEGORY_CHOICES = [
        ("women", "Women"),
        ("men", "Men"),
        ("kids", "Kids"),
    ]

    title = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    video = models.FileField(
        upload_to="video_finds/",
        blank=True,
        null=True
    )

    video_url = models.URLField(
        blank=True,
        null=True
    )

    products = models.ManyToManyField(
        Product,
        related_name="video_finds",
        blank=True
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
