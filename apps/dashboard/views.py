from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect
from django.views.generic import TemplateView, View

from apps.accounts.mixins import AdminRequiredMixin, LoginRequiredMixin, PlayerRequiredMixin
from apps.matches.models import Match

from .stats import admin_dashboard_context, build_player_stats


class AdminDashboardView(AdminRequiredMixin, TemplateView):
    template_name = "admin/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(admin_dashboard_context())
        return context


class PlayerDashboardView(PlayerRequiredMixin, TemplateView):
    template_name = "player/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["player"] = self.request.user.player
        context["stats"] = build_player_stats(self.request.user.player)
        return context


class DashboardRedirectView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        if request.user.is_app_admin:
            return redirect("admin-dashboard")
        return redirect("player-dashboard")


class StatsAPIView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        if request.user.is_app_admin:
            context = admin_dashboard_context()
            return JsonResponse(
                {
                    "total_players": context["total_players"],
                    "total_matches": context["total_matches"],
                    "matches_today": context["matches_today"],
                    "active_players": context["active_players"],
                    "wins_today": context["wins_today"],
                    "leaderboard": [
                        {"rank": row["rank"], "player": row["player"].display_name, "wins": row["wins"]}
                        for row in context["leaderboard"]
                    ],
                }
            )
        stats = build_player_stats(request.user.player)
        stats["last_matches"] = [
            {
                "id": match.id,
                "played_at": match.played_at.isoformat(),
                "team_one": match.team_one_name,
                "team_two": match.team_two_name,
                "score": f"{match.player1_score}-{match.player2_score}",
                "result": "win" if match.winner_id == request.user.player.id else "loss",
            }
            for match in stats["last_matches"]
        ]
        return JsonResponse(stats)


class MatchesAPIView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        qs = Match.objects.select_related("player1__user", "player2__user", "winner__user")
        if request.user.is_player:
            player = request.user.player
            qs = qs.filter(Q(player1=player) | Q(player2=player) | Q(player1_partner=player) | Q(player2_partner=player))
        qs = qs[:50]
        payload = [
            {
                "id": match.id,
                "played_at": match.played_at.isoformat(),
                "team_one": match.team_one_name,
                "team_two": match.team_two_name,
                "score": f"{match.player1_score}-{match.player2_score}",
                "winner": match.winner.display_name,
            }
            for match in qs
        ]
        return JsonResponse({"results": payload})

