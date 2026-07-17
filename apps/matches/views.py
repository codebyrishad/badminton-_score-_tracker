import csv
from datetime import timedelta

from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.generic import DeleteView, DetailView, FormView, ListView, TemplateView

from apps.accounts.mixins import AdminRequiredMixin, LoginRequiredMixin
from apps.dashboard.stats import leaderboard_for_period, make_simple_pdf
from apps.players.models import Player

from .forms import MatchForm
from .models import Match


class MatchListView(LoginRequiredMixin, ListView):
    model = Match
    template_name = "matches/match_list.html"
    context_object_name = "matches"
    paginate_by = 15

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)
        if request.user.is_player and request.resolver_match.url_name == "match-list":
            return redirect("my-match-history")
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        qs = Match.objects.select_related("player1__user", "player2__user", "winner__user")
        if self.request.user.is_player:
            player = self.request.user.player
            qs = qs.filter(Q(player1=player) | Q(player2=player) | Q(player1_partner=player) | Q(player2_partner=player))
        date = parse_date(self.request.GET.get("date") or "")
        player_id = self.request.GET.get("player")
        winner_id = self.request.GET.get("winner")
        if date:
            qs = qs.filter(played_at__date=date)
        if player_id:
            qs = qs.filter(Q(player1_id=player_id) | Q(player2_id=player_id) | Q(player1_partner_id=player_id) | Q(player2_partner_id=player_id))
        if winner_id:
            qs = qs.filter(winner_id=winner_id)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["players"] = Player.objects.select_related("user").all()
        return context


class MatchCreateView(AdminRequiredMixin, FormView):
    template_name = "matches/match_form.html"
    form_class = MatchForm
    success_url = reverse_lazy("match-list")

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Match added successfully.")
        return super().form_valid(form)


class MatchUpdateView(AdminRequiredMixin, FormView):
    template_name = "matches/match_form.html"
    form_class = MatchForm
    success_url = reverse_lazy("match-list")

    def dispatch(self, request, *args, **kwargs):
        self.match = get_object_or_404(Match, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["instance"] = self.match
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["match"] = self.match
        return context

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Match updated successfully.")
        return super().form_valid(form)


class MatchDetailView(LoginRequiredMixin, DetailView):
    model = Match
    template_name = "matches/match_detail.html"
    context_object_name = "match"

    def get_queryset(self):
        qs = Match.objects.select_related("player1__user", "player2__user", "winner__user")
        if self.request.user.is_player:
            player = self.request.user.player
            qs = qs.filter(Q(player1=player) | Q(player2=player) | Q(player1_partner=player) | Q(player2_partner=player))
        return qs


class MatchDeleteView(AdminRequiredMixin, DeleteView):
    model = Match
    template_name = "matches/match_confirm_delete.html"
    success_url = reverse_lazy("match-list")

    def form_valid(self, form):
        messages.success(self.request, "Match deleted successfully.")
        return super().form_valid(form)


class LeaderboardView(LoginRequiredMixin, TemplateView):
    template_name = "matches/leaderboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        period = self.kwargs.get("period", "all")
        context["period"] = period
        context["leaderboard"] = leaderboard_for_period(period)
        return context


class ExportCSVView(AdminRequiredMixin, TemplateView):
    def get(self, request, *args, **kwargs):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="badminton_report.csv"'
        writer = csv.writer(response)
        writer.writerow(["Played At", "Type", "Team 1", "Team 2", "Score", "Winner"])
        for match in Match.objects.select_related("player1__user", "player2__user", "winner__user"):
            writer.writerow([
                match.played_at.strftime("%Y-%m-%d %H:%M"),
                match.get_match_type_display(),
                match.team_one_name,
                match.team_two_name,
                f"{match.player1_score}-{match.player2_score}",
                match.winner,
            ])
        return response


class ExportPDFView(AdminRequiredMixin, TemplateView):
    def get(self, request, *args, **kwargs):
        lines = ["Badminton Score Tracker Report", f"Generated: {timezone.localtime():%Y-%m-%d %H:%M}", ""]
        for row in leaderboard_for_period("all")[:20]:
            lines.append(f"{row['rank']}. {row['player'].display_name} - {row['wins']} wins, {row['matches']} matches")
        response = HttpResponse(make_simple_pdf(lines), content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="badminton_report.pdf"'
        return response

