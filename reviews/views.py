
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from catalog.models import Product
from orders.models import OrderItem
from .models import Review


@login_required
@require_POST
def submit_review(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    # Only customers who received the product can review it
    purchased = OrderItem.objects.filter(
        order__user=request.user,
        order__status="delivered",
        product=product
    ).exists()

    if not purchased:
        messages.error(
            request,
            "You can review this product only after it is delivered."
        )
        return redirect("product_detail", product_id=product.id)

    rating = request.POST.get("rating")
    title = request.POST.get("title", "").strip()
    comment = request.POST.get("comment", "").strip()

    if not rating or not rating.isdigit() or not 1 <= int(rating) <= 5:
        messages.error(request, "Please select a valid rating.")
        return redirect("product_detail", product_id=product.id)

    if not title or not comment:
        messages.error(request, "Please enter a review title and comment.")
        return redirect("product_detail", product_id=product.id)

    review, created = Review.objects.update_or_create(
        product=product,
        user=request.user,
        defaults={
            "rating": int(rating),
            "title": title,
            "comment": comment,
        }
    )

    if created:
        messages.success(request, "Your review has been submitted!")
    else:
        messages.success(request, "Your review has been updated!")

    return redirect("product_detail", product_id=product.id)


@login_required
@require_POST
def delete_review(request, review_id):

    review = get_object_or_404(
        Review,
        id=review_id,
        user=request.user
    )

    product_id = review.product_id
    review.delete()

    messages.success(request, "Your review has been deleted.")

    return redirect("product_detail", product_id=product_id)