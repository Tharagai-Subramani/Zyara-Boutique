
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings

from cart.views import get_user_cart
from cart.models import CartItem
from .models import Order, OrderItem
from catalog.models import Product


def send_order_confirmation_email(order):
    from django.core.mail import EmailMultiAlternatives
    from django.template.loader import render_to_string

    subject = f"Order Confirmed - {order.order_number}"

    text_message = f"""
Dear {order.customer_name},

Your order {order.order_number} has been confirmed.

Total Amount: Rs. {order.total_amount}
Payment: Cash on Delivery

Thank you for shopping with Zyara Boutique!
"""

    html_message = render_to_string(
        "emails/order_confirmation.html",
        {"order": order}
    )

    try:
        email = EmailMultiAlternatives(
            subject,
            text_message,
            settings.DEFAULT_FROM_EMAIL,
            [order.email]
        )

        email.attach_alternative(html_message, "text/html")
        email.send(fail_silently=False)

        return True

    except Exception as error:
        print("Order confirmation email failed:", error)
        return False


def checkout(request):

    # Login is required only when proceeding to checkout.
    if not request.user.is_authenticated:
        messages.info(
            request,
            "Please login or create an account to continue checkout."
        )
        return redirect("/cart/?show_auth=1")

    cart = get_user_cart(request)
    items = cart.items.select_related("product")

    if not items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect("cart:detail")

    subtotal = sum(item.total_price for item in items)

    if request.method == "POST":

        customer_name = request.POST.get("customer_name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        city = request.POST.get("city", "").strip()
        state = request.POST.get("state", "").strip()
        pincode = request.POST.get("pincode", "").strip()

        if not all([
            customer_name, email, phone,
            address, city, state, pincode
        ]):
            messages.error(
                request,
                "Please complete all delivery details."
            )
            return redirect("orders:checkout")

        if not phone.isdigit() or len(phone) != 10:
            messages.error(
                request,
                "Enter a valid 10-digit phone number."
            )
            return redirect("orders:checkout")

        if not pincode.isdigit() or len(pincode) != 6:
            messages.error(
                request,
                "Enter a valid 6-digit pincode."
            )
            return redirect("orders:checkout")

        try:
            with transaction.atomic():

                locked_items = list(
                    CartItem.objects
                    .select_for_update()
                    .filter(cart=cart)
                    .select_related("product")
                )

                if not locked_items:
                    messages.error(
                        request,
                        "Your cart is empty."
                    )
                    return redirect("cart:detail")

                current_total = 0

                for item in locked_items:
                    product = item.product

                    if (
                        not product.is_available
                        or item.quantity > product.stock
                    ):
                        messages.error(
                            request,
                            f"{product.name} is unavailable "
                            "or has insufficient stock."
                        )
                        return redirect("cart:detail")

                    current_total += item.total_price

                order = Order.objects.create(
                    user=request.user,
                    customer_name=customer_name,
                    email=email,
                    phone=phone,
                    address=address,
                    city=city,
                    state=state,
                    pincode=pincode,
                    total_amount=current_total,
                    payment_method="cod"
                )

                for item in locked_items:
                    product = item.product

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        selected_size=item.selected_size,
                        price=item.item_price,
                        quantity=item.quantity
                    )

                    product.stock -= item.quantity
                    product.save(update_fields=["stock"])

                CartItem.objects.filter(cart=cart).delete()

            # Send email only after the order is successfully saved.
            email_sent = send_order_confirmation_email(order)

            if email_sent:
                messages.success(
                    request,
                    "Your order has been placed! "
                    "Confirmation email sent successfully."
                )
            else:
                messages.warning(
                    request,
                    "Your order was placed successfully, "
                    "but the confirmation email could not be sent."
                )

            return redirect(
                "orders:confirmation",
                order_number=order.order_number
            )

        except Exception as error:
            print("Order placement error:", error)

            messages.error(
                request,
                "We couldn't place your order. Please try again."
            )
            return redirect("orders:checkout")

    return render(request, "orders/checkout.html", {
        "items": items,
        "subtotal": subtotal,
    })


def order_confirmation(request, order_number):
    order = get_object_or_404(
        Order,
        order_number=order_number
    )

    if order.user and order.user != request.user:
        return redirect("home")

    return render(request, "orders/confirmation.html", {
        "order": order
    })


@login_required
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(request, "orders/my_orders.html", {
        "orders": orders
    })


@login_required
def order_detail(request, order_number):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        order_number=order_number,
        user=request.user
    )

    return render(request, "orders/order_detail.html", {
        "order": order
    })


@login_required
@require_POST
def cancel_order(request, order_number):

    try:
        with transaction.atomic():

            order = get_object_or_404(
                Order.objects.select_for_update(),
                order_number=order_number,
                user=request.user
            )

            # Only placed and processing orders can be cancelled.
            if order.status not in ["placed", "processing"]:
                messages.error(
                    request,
                    "This order can no longer be cancelled."
                )
                return redirect(
                    "orders:order_detail",
                    order_number=order.order_number
                )

            # Restore product stock.
            for item in order.items.all():

                if item.product_id:
                    product = Product.objects.select_for_update().filter(
                        pk=item.product_id
                    ).first()

                    if product:
                        product.stock += item.quantity
                        product.save(update_fields=["stock"])

            # Update order status.
            order.status = "cancelled"
            order.save(update_fields=["status"])

        messages.success(
            request,
            "Your order has been cancelled successfully."
        )

    except Exception as error:
        print("Order cancellation error:", error)

        messages.error(
            request,
            "Unable to cancel your order. Please try again."
        )

    return redirect(
        "orders:order_detail",
        order_number=order_number
    )
