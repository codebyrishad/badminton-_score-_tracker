from django.contrib import admin

from .models import Match


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("player1", "player2", "player1_score", "player2_score", "winner", "played_at")
    list_filter = ("match_type", "played_at")
    search_fields = ("player1__user__username", "player2__user__username", "winner__user__username")
    readonly_fields = ("winner", "created_at")
