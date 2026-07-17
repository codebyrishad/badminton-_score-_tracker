from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse


class Player(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="player")
    nickname = models.CharField(max_length=80, blank=True)
    profile_image = models.FileField(
        upload_to="players/",
        blank=True,
        null=True,
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp", "gif"])],
    )
    joined_date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["user__username"]

    def __str__(self):
        return self.display_name

    @property
    def display_name(self):
        return self.nickname or self.user.get_full_name() or self.user.username

    @property
    def is_active(self):
        return self.user.is_active

    def get_absolute_url(self):
        return reverse("player-detail", kwargs={"pk": self.pk})
