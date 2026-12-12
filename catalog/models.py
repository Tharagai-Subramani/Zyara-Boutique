
from django.db import models


class Category(models.Model):

    DEPARTMENT_CHOICES = [
        ("women", "Women"),
        ("men", "Men"),
        ("kids", "Kids"),
    ]

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    department = models.CharField(
        max_length=20,
        choices=DEPARTMENT_CHOICES,
        default="women"
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subcategories"
    )

    def __str__(self):
        return self.name



class Product(models.Model):

    CATEGORY_CHOICES = [
        ("women", "Women"),
        ("men", "Men"),
        ("kids", "Kids"),
    ]

    name = models.CharField(max_length=200)

    sku = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        null=True
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="products"
    )

    department = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    description = models.TextField()

    price = models.DecimalField(max_digits=10, decimal_places=2)

    discount_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True
    )

    fabric = models.CharField(max_length=100, blank=True)
    color = models.CharField(max_length=50, blank=True)

    available_sizes = models.CharField(
        max_length=200,
        blank=True,
        help_text="Example: S, M, L, XL"
    )

    specifications = models.TextField(blank=True)

    stock = models.PositiveIntegerField(default=0)

    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        default=0.0
    )

    is_featured = models.BooleanField(default=False)
    is_bestseller = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class ProductImage(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="additional_images"
    )

    image = models.ImageField(
        upload_to="products/gallery/"
    )

    alt_text = models.CharField(
        max_length=200,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.product.name}"
