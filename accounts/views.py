
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme

from orders.models import Order


def get_safe_next_url(request):
    next_url = request.POST.get("next") or request.GET.get("next")

    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure()
    ):
        return next_url

    return None


def register(request):
    next_url = get_safe_next_url(request)

    if request.user.is_authenticated:
        return redirect(next_url or "accounts:my_account")

    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                "Your account has been created successfully!"
            )

            return redirect(
                get_safe_next_url(request) or "accounts:my_account"
            )
    else:
        form = UserCreationForm()

    return render(request, "accounts/register.html", {
        "form": form,
        "next_url": next_url
    })


def user_login(request):
    next_url = get_safe_next_url(request)

    if request.user.is_authenticated:
        return redirect(next_url or "accounts:my_account")

    if request.method == "POST":
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                "Welcome back to Zyara Boutique!"
            )

            return redirect(
                get_safe_next_url(request) or "accounts:my_account"
            )
    else:
        form = AuthenticationForm()

    return render(request, "accounts/login.html", {
        "form": form,
        "next_url": next_url
    })


@require_POST
def user_logout(request):
    logout(request)
    messages.success(request, "You have logged out successfully.")
    return redirect("home")


@login_required
def my_account(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by("-created_at")

    context = {
        "customer": request.user,
        "total_orders": orders.count(),
        "recent_orders": orders[:3],
    }

    return render(
        request,
        "accounts/my_account.html",
        context
    )
