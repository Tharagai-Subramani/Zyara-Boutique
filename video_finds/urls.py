from django.urls import path
from . import views

app_name = "video_finds"

urlpatterns = [
    path("", views.video_find_list, name="video_find_list"),
    path("<int:video_id>/", views.video_find_detail, name="video_find_detail"),
]