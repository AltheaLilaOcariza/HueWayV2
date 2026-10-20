
from django.urls import path
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path(
        "",
        TemplateView.as_view(
            template_name="preferences/settings.html"
        ),
        name="manage_settings",
    ),
    path(
        "languages/",
        views.preview_languages,
        name="preview_languages"
    ),
    path(
        "edit-profile/",
        TemplateView.as_view(template_name="accounts/edit_profile.html"),
        name="edit_profile",
    ),
]
