from django.urls import path
from django.views.generic import RedirectView  # CHANGED: replaced TemplateView, which is no longer used
from . import views


urlpatterns = [
    path(
        "",
        views.manage_settings,
        name="manage_settings",
    ),
    path(
        "languages/",
        views.preview_languages,
        name="preview_languages",
    ),
    path(
        "font-size/",
        views.font_size,
        name="font_size",
    ),
    
    path(
        "edit-profile/",
        RedirectView.as_view(pattern_name="edit_profile", permanent=False),
        name="settings_edit_profile",
    ),
]