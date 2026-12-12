
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Cart, CartItem
from catalog.models import Product


def get_user_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(
            user=request.user,
            defaults={"session_key": ""}
        )
    else:
        if not request.session.session_key:
            request.session.create()

        cart, created = Cart.objects.get_or_create(
            session_key=request.session.session_key,
            user=None
        )

    return cart


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_available=True
    )

    cart = get_user_cart(request)

    if product.stock < 1:
        messages.error(request, "This product is out of stock.")
        return redirect(request.META.get("HTTP_REFERER", "/catalog/"))

    # Get available sizes from the product
    available_sizes = [
        size.strip()
        for size in product.available_sizes.split(",")
        if size.strip()
    ]

    selected_size = request.POST.get("selected_size", "").strip()

    # Validate size selection
    if available_sizes and selected_size not in available_sizes:
        messages.error(
            request,
            "Please select a valid size before adding to cart."
        )
        return redirect(request.META.get("HTTP_REFERER", "/catalog/"))

    # Validate quantity
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity < 1:
        messages.error(request, "Please select a valid quantity.")
        return redirect(request.META.get("HTTP_REFERER", "/catalog/"))

    if quantity > product.stock:
        messages.error(
            request,
            f"Only {product.stock} items are available."
        )
        return redirect(request.META.get("HTTP_REFERER", "/catalog/"))

    # Find or create cart item using product and selected size
    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        selected_size=selected_size,
        defaults={"quantity": quantity}
    )

    if not created:
        new_quantity = item.quantity + quantity

        if new_quantity <= product.stock:
            item.quantity = new_quantity
            item.save()
        else:
            messages.warning(
                request,
                f"Only {product.stock} items are available in total."
            )
            return redirect("cart:detail")

    messages.success(request, "Product added to your cart!")
    return redirect("cart:detail")


def cart_detail(request):
    cart = get_user_cart(request)
    items = cart.items.select_related("product")
    subtotal = sum(item.total_price for item in items)

    context = {
        "cart": cart,
        "items": items,
        "subtotal": subtotal,
    }

    return render(request, "cart/cart_detail.html", context)


@require_POST
def update_cart(request, item_id):
    cart = get_user_cart(request)

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart=cart
    )

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity < 1:
        item.delete()

    elif quantity <= item.product.stock:
        item.quantity = quantity
        item.save()

    else:
        messages.error(
            request,
            f"Only {item.product.stock} items are available."
        )

    return redirect("cart:detail")


@require_POST
def remove_from_cart(request, item_id):
    cart = get_user_cart(request)

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart=cart
    )

    item.delete()

    messages.success(request, "Product removed from cart.")

    return redirect("cart:detail")
