from django.urls import path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path("register/", views.register, name="register"),
    path("preview/edit-profile/", views.preview_edit_profile, name="preview_edit_profile"),
    path("login/", TemplateView.as_view(template_name="accounts/login.html"), name="login"),
]