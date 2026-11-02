from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

# Create your views here.
from .forms import RegistrationForm


def register(request):
    if request.user.is_authenticated:
        return redirect("scan")

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Account created. Please log in.")
        return redirect("account_login")

    return render(request, "accounts/register.html", {"form": form})

def preview_edit_profile(request):
    return render(request, "accounts/edit_profile.html")
    
@login_required
def scan_view(request):
    return render(request, 'recognition/scan.html')

@login_required
def scan_history_view(request):
    return render(request, 'recognition/scan_history.html')