from django import forms

from apps.players.models import Player

from .models import Match


class MatchForm(forms.ModelForm):
    class Meta:
        model = Match
        fields = [
            "match_type",
            "player1",
            "player1_partner",
            "player2",
            "player2_partner",
            "player1_score",
            "player2_score",
            "played_at",
        ]
        widgets = {
            "played_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        active_players = Player.objects.select_related("user").filter(user__is_active=True)
        for name in ["player1", "player1_partner", "player2", "player2_partner"]:
            self.fields[name].queryset = active_players
        self.fields["player1_partner"].required = False
        self.fields["player2_partner"].required = False
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["match_type"].widget.attrs["class"] = "form-select"
        for name in ["player1", "player1_partner", "player2", "player2_partner"]:
            self.fields[name].widget.attrs["class"] = "form-select"
