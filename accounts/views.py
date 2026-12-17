from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_not_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .forms import LoginForm, SignupForm


def _safe_next(request):
    """ honour ?next= only when it is a same-site, relative URL."""
    next_url = request.POST.get("next") or request.GET.get("next") or ""
    if url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return reverse("todos:index")


@login_not_required
@never_cache
def signup(request):
    if request.user.is_authenticated:
        return redirect("todos:index")
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("todos:index")
    else:
        form = SignupForm()
    return render(request, "signup.html", {"form": form})


@login_not_required
@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect("todos:index")
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect(_safe_next(request))
    else:
        form = LoginForm(request)
    return render(
        request,
        "registration/login.html",
        {"form": form, "next": request.GET.get("next", "")},
    )


@login_not_required
@require_POST
@never_cache
def logout_view(request):
    logout(request)
    return redirect("login")
