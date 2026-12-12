from django.shortcuts import render
from catalog.models import Category, Product


def home(request):

    categories = Category.objects.filter(
        parent__isnull=True
    ).order_by("name")

    featured_products = Product.objects.filter(
        is_available=True,
        is_featured=True
    )[:8]

    return render(
        request,
        "home.html",
        {
            "categories": categories,
            "featured_products": featured_products,
        }
    )


def about(request):
    return render(request, "about.html")
def contact(request):
    return render(request, "contact.html")