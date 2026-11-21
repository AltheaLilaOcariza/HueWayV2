from allauth.account.views import LoginView
from allauth.account.views import LoginView, PasswordSetView
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path ("admin-recovery/", views.admin_recovery, name="admin_recovery"),

    path("register/", views.register, name="register"),

    # NEW: real edit profile page (URL: /accounts/edit-profile/)
    path("edit-profile/", views.edit_profile, name="edit_profile"),
    # CHANGED: old preview URL now points to the real view so old links still work
    path("preview/edit-profile/", views.edit_profile, name="preview_edit_profile"),

    # Block allauth's own signup form: send people to your register page instead
    path("signup/", RedirectView.as_view(pattern_name="register", permanent=False)),

    # Login: allauth's view (so POST works), rendered with your template
    path("login/", LoginView.as_view(template_name="accounts/login.html"), name="account_login"),

    # Password Set
    path("password/set/",
     PasswordSetView.as_view(
         template_name="accounts/password_set.html",
         success_url=reverse_lazy("scan"),
     ),
     name="account_set_password"),

    # Password reset: Django's built-in views

path(
    "password-reset/",
    auth_views.PasswordResetView.as_view(
        template_name="accounts/password_reset_form.html",
        email_template_name="accounts/password_reset_email.txt",
        html_email_template_name="accounts/password_reset_email.html",
        subject_template_name="accounts/password_reset_subject.txt",
        success_url=reverse_lazy("password_reset_done"),
    ),
    name="password_reset",
),

path(
    "password-reset/done/",
    auth_views.PasswordResetDoneView.as_view(
        template_name="accounts/password_reset_done.html"
    ),
    name="password_reset_done",
),

path(
    "reset/<uidb64>/<token>/",
    auth_views.PasswordResetConfirmView.as_view(
        template_name="accounts/password_reset_confirm.html"
    ),
    name="password_reset_confirm",
),

path(
    "reset/done/",
    auth_views.PasswordResetCompleteView.as_view(
        template_name="accounts/password_reset_complete.html"
    ),
    name="password_reset_complete",
),


]
