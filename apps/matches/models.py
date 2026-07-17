from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone

from apps.players.models import Player


class Match(models.Model):
    class MatchType(models.TextChoices):
        SINGLES = "SINGLES", "Singles"
        DOUBLES = "DOUBLES", "Doubles"

    match_type = models.CharField(max_length=20, choices=MatchType.choices, default=MatchType.SINGLES)
    player1 = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="matches_as_player1")
    player2 = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="matches_as_player2")
    player1_partner = models.ForeignKey(
        Player, on_delete=models.SET_NULL, related_name="matches_as_player1_partner", blank=True, null=True
    )
    player2_partner = models.ForeignKey(
        Player, on_delete=models.SET_NULL, related_name="matches_as_player2_partner", blank=True, null=True
    )
    player1_score = models.PositiveIntegerField()
    player2_score = models.PositiveIntegerField()
    winner = models.ForeignKey(Player, on_delete=models.SET_NULL, related_name="wins", blank=True, null=True)
    played_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-played_at", "-id"]

    def __str__(self):
        return f"{self.player1} vs {self.player2} on {self.played_at:%Y-%m-%d}"

    def clean(self):
        players = [self.player1_id, self.player2_id, self.player1_partner_id, self.player2_partner_id]
        selected = [player for player in players if player]
        if len(selected) != len(set(selected)):
            raise ValidationError("Players cannot play against themselves or appear on both sides.")
        if self.player1_score == self.player2_score:
            raise ValidationError("A badminton match cannot end in a draw.")
        if self.match_type == self.MatchType.DOUBLES and (not self.player1_partner_id or not self.player2_partner_id):
            raise ValidationError("Doubles matches require a partner for each side.")
        if self.match_type == self.MatchType.SINGLES:
            self.player1_partner = None
            self.player2_partner = None

    def save(self, *args, **kwargs):
        self.full_clean()
        self.winner = self.player1 if self.player1_score > self.player2_score else self.player2
        super().save(*args, **kwargs)

    @property
    def loser(self):
        return self.player2 if self.winner_id == self.player1_id else self.player1

    @property
    def team_one_name(self):
        if self.player1_partner_id:
            return f"{self.player1} / {self.player1_partner}"
        return str(self.player1)

    @property
    def team_two_name(self):
        if self.player2_partner_id:
            return f"{self.player2} / {self.player2_partner}"
        return str(self.player2)

    def get_absolute_url(self):
        return reverse("match-detail", kwargs={"pk": self.pk})

