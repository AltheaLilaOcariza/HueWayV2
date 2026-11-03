from django.db import models
from django.conf import settings


class UserPreferences(models.Model):
    FONT_CHOICES = [
        ("Poppins", "Poppins"),
        ("Arial", "Arial"),
        ("Georgia", "Georgia"),
        ("Oswald", "Oswald"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="preferences"
    )

    font_family = models.CharField(
        max_length=50,
        choices=FONT_CHOICES,
        default="Poppins"
    )

    font_size = models.PositiveIntegerField(default=16)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s preferences"
