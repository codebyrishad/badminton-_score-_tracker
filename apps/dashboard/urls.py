from django.urls import path

from apps.accounts.views import home_redirect

from .views import AdminDashboardView, DashboardRedirectView, MatchesAPIView, PlayerDashboardView, StatsAPIView

urlpatterns = [
    path("", home_redirect, name="home"),
    path("dashboard/", DashboardRedirectView.as_view(), name="dashboard"),
    path("admin/", AdminDashboardView.as_view(), name="admin-dashboard"),
    path("player/", PlayerDashboardView.as_view(), name="player-dashboard"),
    path("api/stats/", StatsAPIView.as_view(), name="api-stats"),
    path("api/matches/", MatchesAPIView.as_view(), name="api-matches"),
]
