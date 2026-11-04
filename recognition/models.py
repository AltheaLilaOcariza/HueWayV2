from django.db import models
from django.conf import settings
from django.utils.translation import gettext as _

class Scan(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="scans",
    )
    hex = models.CharField(max_length=7)                 # "#FF7F50"
    name = models.CharField(max_length=50)               # "Coral"
    palette = models.JSONField(default=list, blank=True) # [{"hex": "...", "percent": 40}, ...]
    image = models.ImageField(upload_to="scans/%Y/%m/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "-created_at"])]

    def __str__(self):
        return f"{self.name} {self.hex} ({self.user})"

    @property
    def translated_name(self):
        # Dynamically evaluate translation for the stored color name string
        return _(self.name)
