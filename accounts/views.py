from django.contrib.auth import login
from django.shortcuts import redirect, render

# Create your views here.
from .forms import RegistrationForm


def register(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        return redirect("home")

    return render(request, "accounts/register.html", {"form": form})
def preview_edit_profile(request):
    return render(request, "accounts/edit_profile.html")