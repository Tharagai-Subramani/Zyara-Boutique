from django import template
from django.conf import settings

register = template.Library()


@register.filter
def image_url(image):
    if not image:
        return ""

    image_path = getattr(image, "name", "")

    if not image_path:
        return ""

    # Local development
    if settings.DEBUG:
        return image.url

    # Production: ImageKit CDN
    endpoint = getattr(
        settings,
        "IMAGEKIT_URL_ENDPOINT",
        ""
    ).rstrip("/")

    if endpoint:
        return f"{endpoint}/media/{image_path.lstrip('/')}"

    return image.url