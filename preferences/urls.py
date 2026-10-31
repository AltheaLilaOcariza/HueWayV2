from django.urls import path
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
]
