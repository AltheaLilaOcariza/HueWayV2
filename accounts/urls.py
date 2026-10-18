from django.urls import path

from . import views

urlpatterns = [
    path("register/", views.register, name="register"),
    path("preview/edit-profile/", views.preview_edit_profile, name="preview_edit_profile"),
]