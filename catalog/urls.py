from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.product_list, name="product_list"),

    path(
        "<str:department>/",
        views.department_products,
        name="department_products"
    ),

    path(
        "category/<slug:slug>/",
        views.category_products,
        name="category_products"
    ),

    path(
        "product/<int:product_id>/",
        views.product_detail,
        name="product_detail"
    ),
]