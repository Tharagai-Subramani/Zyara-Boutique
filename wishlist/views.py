
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from catalog.models import Product
from .models import Wishlist


@login_required
def add_to_wishlist(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(Product, id=product_id)

        _, created = Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )

        if created:
            messages.success(request, "Added to your wishlist.")
        else:
            messages.info(request, "This product is already in your wishlist.")

    return redirect(request.META.get("HTTP_REFERER", "home"))


@login_required
def remove_from_wishlist(request, product_id):
    if request.method == "POST":
        Wishlist.objects.filter(
            user=request.user,
            product_id=product_id
        ).delete()

        messages.success(request, "Product removed from your wishlist.")

    return redirect("wishlist:my_wishlist")


@login_required
def my_wishlist(request):
    wishlist_items = list(
        Wishlist.objects.filter(
            user=request.user
        ).select_related("product")
    )

    for item in wishlist_items:
        item.available_sizes = [
            size.strip()
            for size in item.product.available_sizes.split(",")
            if size.strip()
        ]

    return render(
        request,
        "wishlist/my_wishlist.html",
        {"wishlist_items": wishlist_items}
    )
