from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import UserPreferences


@login_required
def manage_settings(request):
    return render(request, "preferences/settings.html")


@login_required
def preview_languages(request):
    return render(request, "preferences/languages.html")


@login_required
def font_size(request):
    preferences = {
    "font_family": request.session.get("font_family", "Poppins"),
    "font_size": request.session.get("font_size", 16),
}

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "reset":
            preferences.font_family = "Poppins"
            preferences.font_size = 16
            preferences.save()

        elif action == "save":
            font_family = request.POST.get("font_family")
            font_size = request.POST.get("font_size")

            valid_fonts = ["Poppins", "Arial", "Georgia", "Oswald"]

            if font_family in valid_fonts and font_size:
                try:
                    size = int(font_size)

                    if 10 <= size <= 48:
                        preferences.font_family = font_family
                        preferences.font_size = size
                        preferences.save()
                except ValueError:
                    pass

        return redirect("font_size")

    return render(
        request,
        "preferences/font_size.html",
        {"preferences": preferences}
    )
