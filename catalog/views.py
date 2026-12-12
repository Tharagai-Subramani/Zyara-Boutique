from decimal import Decimal, InvalidOperation

from django.shortcuts import render, get_object_or_404
from django.db.models import DecimalField, Avg
from django.db.models.functions import Coalesce

from .models import Product, Category
from wishlist.models import Wishlist
from orders.models import OrderItem


def get_wishlist_product_ids(request):
    if request.user.is_authenticated:
        return list(
            Wishlist.objects.filter(
                user=request.user
            ).values_list("product_id", flat=True)
        )

    return []


def get_category_tree_ids(category):
    """
    Get the selected category and all its nested subcategories.
    """

    category_ids = [category.id]

    children = Category.objects.filter(parent=category)

    for child in children:
        category_ids.extend(get_category_tree_ids(child))

    return category_ids


def apply_product_filters(request, products):

    base_products = products

    search_query = request.GET.get("q", "").strip()

    if search_query:
        products = products.filter(
            name__icontains=search_query
        )

    fabric_options = (
        base_products.values_list("fabric", flat=True)
        .distinct()
        .order_by("fabric")
    )

    color_options = (
        base_products.values_list("color", flat=True)
        .distinct()
        .order_by("color")
    )

    selected_fabric = request.GET.get("fabric", "").strip()

    if selected_fabric:
        products = products.filter(
            fabric__iexact=selected_fabric
        )

    selected_color = request.GET.get("color", "").strip()

    if selected_color:
        products = products.filter(
            color__iexact=selected_color
        )

    products = products.annotate(
        final_price=Coalesce(
            "discount_price",
            "price",
            output_field=DecimalField(
                max_digits=10,
                decimal_places=2
            )
        )
    )

    min_price = request.GET.get("min_price", "").strip()

    if min_price:
        try:
            min_value = Decimal(min_price)

            if min_value >= 0:
                products = products.filter(
                    final_price__gte=min_value
                )
            else:
                min_price = ""

        except (InvalidOperation, ValueError):
            min_price = ""

    max_price = request.GET.get("max_price", "").strip()

    if max_price:
        try:
            max_value = Decimal(max_price)

            if max_value >= 0:
                products = products.filter(
                    final_price__lte=max_value
                )
            else:
                max_price = ""

        except (InvalidOperation, ValueError):
            max_price = ""

    sort = request.GET.get("sort", "")

    if sort == "low":
        products = products.order_by("final_price")

    elif sort == "high":
        products = products.order_by("-final_price")

    return products, {
        "search_query": search_query,
        "fabric_options": fabric_options,
        "color_options": color_options,
        "selected_fabric": selected_fabric,
        "selected_color": selected_color,
        "min_price": min_price,
        "max_price": max_price,
        "sort": sort,
    }


def product_list(request):

    products = Product.objects.filter(
        is_available=True
    )

    categories = Category.objects.filter(
        parent__isnull=True
    ).order_by("name")

    products, filter_context = apply_product_filters(
        request,
        products
    )

    context = {
        "products": products,
        "categories": categories,
        "wishlist_product_ids": get_wishlist_product_ids(request),
        **filter_context,
    }

    return render(
        request,
        "catalog/product_list.html",
        context
    )


def department_products(request, department):

    valid_departments = ["women", "men", "kids"]

    if department not in valid_departments:
        return render(
            request,
            "404.html",
            status=404
        )

    products = Product.objects.filter(
        department=department,
        is_available=True
    )

    categories = Category.objects.filter(
        department=department,
        parent__isnull=True
    ).order_by("name")

    products, filter_context = apply_product_filters(
        request,
        products
    )

    context = {
        "products": products,
        "department": department.title(),
        "categories": categories,
        "wishlist_product_ids": get_wishlist_product_ids(request),
        **filter_context,
    }

    return render(
        request,
        "catalog/product_list.html",
        context
    )


def category_products(request, slug):

    category = get_object_or_404(
        Category,
        slug=slug
    )

    category_ids = get_category_tree_ids(category)

    products = Product.objects.filter(
        category_id__in=category_ids,
        department=category.department,
        is_available=True
    ).distinct()

    subcategories = category.subcategories.all().order_by("name")

    products, filter_context = apply_product_filters(
        request,
        products
    )

    context = {
        "category": category,
        "department": category.department.title(),
        "categories": subcategories,
        "subcategories": subcategories,
        "products": products,
        "wishlist_product_ids": get_wishlist_product_ids(request),
        **filter_context,
    }

    return render(
    request,
    "catalog/product_list.html",
    context
    )


def product_detail(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        is_available=True
    )

    wishlist_product_ids = get_wishlist_product_ids(request)

    available_sizes = [
        size.strip()
        for size in product.available_sizes.split(",")
        if size.strip()
    ]

    reviews = product.reviews.select_related("user").all()

    rating_data = reviews.aggregate(
        average_rating=Avg("rating")
    )

    average_rating = rating_data["average_rating"] or 0
    review_count = reviews.count()

    can_review = False
    user_review = None

    if request.user.is_authenticated:

        can_review = OrderItem.objects.filter(
            order__user=request.user,
            order__status="delivered",
            product=product
        ).exists()

        user_review = reviews.filter(
            user=request.user
        ).first()

    return render(
        request,
        "catalog/product_detail.html",
        {
            "product": product,
            "wishlist_product_ids": wishlist_product_ids,
            "available_sizes": available_sizes,
            "reviews": reviews,
            "average_rating": average_rating,
            "review_count": review_count,
            "can_review": can_review,
            "user_review": user_review,
        }
    )