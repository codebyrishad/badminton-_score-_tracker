from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import DeleteView, DetailView, FormView, ListView, TemplateView

from apps.accounts.mixins import AdminRequiredMixin, LoginRequiredMixin
from apps.dashboard.stats import build_player_stats

from .forms import PlayerForm
from .models import Player


class PlayerListView(AdminRequiredMixin, ListView):
    model = Player
    template_name = "players/player_list.html"
    context_object_name = "players"
    paginate_by = 12

    def get_queryset(self):
        qs = Player.objects.select_related("user")
        query = self.request.GET.get("q")
        status = self.request.GET.get("status")
        if query:
            qs = qs.filter(Q(nickname__icontains=query) | Q(user__username__icontains=query) | Q(user__email__icontains=query))
        if status == "active":
            qs = qs.filter(user__is_active=True)
        elif status == "inactive":
            qs = qs.filter(user__is_active=False)
        return qs


class PlayerCreateView(AdminRequiredMixin, FormView):
    template_name = "players/player_form.html"
    form_class = PlayerForm
    success_url = reverse_lazy("player-list")

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Player created successfully.")
        return super().form_valid(form)


class PlayerUpdateView(AdminRequiredMixin, FormView):
    template_name = "players/player_form.html"
    form_class = PlayerForm
    success_url = reverse_lazy("player-list")

    def dispatch(self, request, *args, **kwargs):
        self.player = get_object_or_404(Player, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["player"] = self.player
        return kwargs

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Player updated successfully.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["player"] = self.player
        return context


class PlayerDeleteView(AdminRequiredMixin, DeleteView):
    model = Player
    template_name = "players/player_confirm_delete.html"
    success_url = reverse_lazy("player-list")

    def form_valid(self, form):
        user = self.object.user
        user.delete()
        messages.success(self.request, "Player deleted successfully.")
        return redirect(self.success_url)


class PlayerDetailView(AdminRequiredMixin, DetailView):
    model = Player
    template_name = "players/player_detail.html"
    context_object_name = "player"

    def get_queryset(self):
        return Player.objects.select_related("user")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["stats"] = build_player_stats(self.object)
        return context


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "player/profile.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)
        if request.user.is_app_admin:
            return redirect("admin-dashboard")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["player"] = self.request.user.player
        context["stats"] = build_player_stats(self.request.user.player)
        return context



