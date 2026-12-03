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

    if request.method == "POST" and not form.is_valid():
        print("REGISTRATION ERRORS:", form.errors)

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
