from django.urls import path

from .views import (
    ExportCSVView,
    ExportPDFView,
    LeaderboardView,
    MatchCreateView,
    MatchDeleteView,
    MatchDetailView,
    MatchListView,
    MatchUpdateView,
)

urlpatterns = [
    path("", MatchListView.as_view(), name="match-list"),
    path("history/me/", MatchListView.as_view(), name="my-match-history"),
    path("add/", MatchCreateView.as_view(), name="match-add"),
    path("<int:pk>/", MatchDetailView.as_view(), name="match-detail"),
    path("<int:pk>/edit/", MatchUpdateView.as_view(), name="match-edit"),
    path("<int:pk>/delete/", MatchDeleteView.as_view(), name="match-delete"),
    path("leaderboard/<str:period>/", LeaderboardView.as_view(), name="leaderboard"),
    path("reports/csv/", ExportCSVView.as_view(), name="export-csv"),
    path("reports/pdf/", ExportPDFView.as_view(), name="export-pdf"),
]
