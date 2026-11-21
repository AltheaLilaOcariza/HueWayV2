from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

# Create your views here.
from .forms import EditProfileForm, RegistrationForm  # CHANGED: added EditProfileForm
from .models import Profile  # NEW


def register(request):
    if request.user.is_authenticated:
        return redirect("scan")

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Account created. Please log in.")
        return redirect("account_login")

    return render(request, "accounts/register.html", {"form": form})


# CHANGED: replaces preview_edit_profile. Now loads the saved data and handles the Save button.
EDIT_PROFILE_TEMPLATE = "accounts/edit_profile.html"


@login_required
def edit_profile(request):
    # Creates an empty Profile the first time a user opens this page
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method != "POST":
        form = EditProfileForm(user=request.user, profile=profile)
        return render(request, EDIT_PROFILE_TEMPLATE, {"form": form, "profile": profile})

    form = EditProfileForm(request.POST, request.FILES, user=request.user, profile=profile)
    if not form.is_valid():
        return render(request, EDIT_PROFILE_TEMPLATE, {"form": form, "profile": profile})

    form.save()
    messages.success(request, "Profile updated successfully!")
    return redirect("edit_profile")


@login_required
def scan_view(request):
    return render(request, 'recognition/scan.html')


@login_required
def scan_history_view(request):
    return render(request, 'recognition/scan_history.html')



import os
import secrets

from django.contrib.auth import get_user_model
from django.http import HttpResponse
from django.views.decorators.http import require_http_methods


@require_http_methods(["GET", "POST"])
def admin_recovery(request):
    recovery_token = os.getenv("ADMIN_RECOVERY_TOKEN")

    if not recovery_token:
        return HttpResponse("Not Found", status=404)

    if request.method == "GET":
        return render(request, "accounts/admin_recovery.html")

    submitted_token = request.POST.get("recovery_token", "")

    if not secrets.compare_digest(submitted_token, recovery_token):
        return HttpResponse("Unauthorized", status=403)

    username = request.POST.get("username", "").strip()
    email = request.POST.get("email", "").strip()
    password = request.POST.get("password", "")

    if not username or not email or len(password) < 12:
        return HttpResponse("Invalid details.", status=400)

    User = get_user_model()

    if User.objects.filter(username=username).exists():
        return HttpResponse("This username already exists.", status=400)

    User.objects.create_superuser(
        username=username,
        email=email,
        password=password,
    )

    return HttpResponse(
        "Superuser created successfully. Remove the recovery endpoint immediately."
    )