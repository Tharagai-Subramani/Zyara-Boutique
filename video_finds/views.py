from django.shortcuts import render, get_object_or_404
from .models import VideoFind


def video_find_list(request):
    videos = VideoFind.objects.filter(is_active=True).prefetch_related("products")

    category = request.GET.get("category")

    if category in ["women", "men", "kids"]:
        videos = videos.filter(category=category)

    return render(
        request,
        "video_finds/video_find_list.html",
        {
            "videos": videos,
            "selected_category": category,
        }
    )


def video_find_detail(request, video_id):
    video = get_object_or_404(
        VideoFind.objects.prefetch_related("products"),
        id=video_id,
        is_active=True
    )

    return render(
        request,
        "video_finds/video_find_detail.html",
        {"video": video}
    )