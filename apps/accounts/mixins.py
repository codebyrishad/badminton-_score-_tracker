from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_app_admin

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect("player-dashboard")
        return super().handle_no_permission()


class PlayerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_player

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect("admin-dashboard")
        return super().handle_no_permission()
