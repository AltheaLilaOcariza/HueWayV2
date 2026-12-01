import re  # NEW: used to validate the contact number

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction  # NEW: saves User and Profile together

from .models import Profile  # NEW

User = get_user_model()


class RegistrationForm(UserCreationForm):
    full_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    agree_to_terms = forms.BooleanField(
        required=True,
        error_messages={
            "required": "You must agree to the Terms of Service and Privacy Policy to register."
        }
    )

    class Meta:
        model = User
        fields = ("full_name", "username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Text shown inside the pill inputs (matches the mockup labels)
        labels = {
            "full_name": "Full name",
            "username": "Username",
            "email": "Email",
            "password1": "Password",
            "password2": "Confirm Password",
        }
        for name, label in labels.items():
            field = self.fields[name]
            field.label = ""
            field.help_text = ""
            field.widget.attrs.update({"placeholder": label, "aria-label": label})
        self.fields["email"].widget.attrs["autocomplete"] = "email"
        self.fields["password1"].widget.attrs["autocomplete"] = "new-password"
        self.fields["password2"].widget.attrs["autocomplete"] = "new-password"

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        first, _, last = self.cleaned_data["full_name"].strip().partition(" ")
        user.first_name, user.last_name = first, last
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


# NEW: everything below is the Edit Profile form
class EditProfileForm(forms.Form):
    full_name = forms.CharField(max_length=150)
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    contact_number = forms.CharField(max_length=20, required=False)
    avatar = forms.ImageField(required=False)

    def __init__(self, *args, user, profile: Profile, **kwargs):
        # Pre-fill the form with the user's current data
        kwargs.setdefault(
            "initial",
            {
                "full_name": user.get_full_name() or user.username,
                "username": user.username,
                "email": user.email,
                "contact_number": profile.contact_number,
            },
        )
        super().__init__(*args, **kwargs)
        self.user = user
        self.profile = profile

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        User._meta.get_field("username").run_validators(username)
        # exclude(pk=...) lets the user keep their own username
        if User.objects.filter(username__iexact=username).exclude(pk=self.user.pk).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.user.pk).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_contact_number(self):
        number = self.cleaned_data["contact_number"].strip()
        if number and not re.fullmatch(r"[0-9+()\-\s]{7,20}", number):
            raise forms.ValidationError("Enter a valid contact number.")
        return number

    @transaction.atomic
    def save(self) -> None:
        data = self.cleaned_data

        # Full name is stored in first_name / last_name (same as registration)
        first, _, last = data["full_name"].strip().partition(" ")
        self.user.first_name = first
        self.user.last_name = last.strip()
        self.user.username = data["username"]
        self.user.email = data["email"]
        self.user.save(update_fields=["first_name", "last_name", "username", "email"])

        self.profile.contact_number = data["contact_number"]
        if data["avatar"]:  # only replace the photo if a new one was chosen
            self.profile.avatar = data["avatar"]
        self.profile.save()