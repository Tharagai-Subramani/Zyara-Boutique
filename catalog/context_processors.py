from .models import Category


def navigation_categories(request):

    return {
        "women_categories": Category.objects.filter(
            department="women",
            parent__isnull=True
        ).order_by("name"),

        "men_categories": Category.objects.filter(
            department="men",
            parent__isnull=True
        ).order_by("name"),

        "kids_categories": Category.objects.filter(
            department="kids",
            parent__isnull=True
        ).order_by("name"),
    }