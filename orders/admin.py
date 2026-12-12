
from django.contrib import admin, messages
from django.core.mail import send_mail
from django.conf import settings

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "order_number",
        "customer_name",
        "phone",
        "total_amount",
        "status",
        "created_at"
    )

    list_filter = ("status", "created_at")
    search_fields = ("order_number", "customer_name", "phone")
    inlines = [OrderItemInline]

    def save_model(self, request, obj, form, change):

        previous_status = None

        if change and obj.pk:
            previous_status = (
                Order.objects
                .filter(pk=obj.pk)
                .values_list("status", flat=True)
                .first()
            )

        super().save_model(request, obj, form, change)

        # Send email only when an existing order status changes
        if previous_status and previous_status != obj.status:

            status_label = dict(Order.STATUS_CHOICES).get(
                obj.status,
                obj.status
            )

            subject = (
                f"Order Update - {obj.order_number}"
            )

            message = f"""
Dear {obj.customer_name},

Your Zyara Boutique order has been updated!

Order Number: {obj.order_number}

New Order Status: {status_label}

Total Amount: Rs. {obj.total_amount}

Thank you for shopping with Zyara Boutique.

With love,
Team Zyara Boutique
"""

            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [obj.email],
                    fail_silently=False
                )

                self.message_user(
                    request,
                    f"Order status updated. Email sent to {obj.email}.",
                    messages.SUCCESS
                )

            except Exception as error:
                print("Status update email failed:", error)

                self.message_user(
                    request,
                    "Order status updated, but the customer email could not be sent.",
                    messages.WARNING
                )
