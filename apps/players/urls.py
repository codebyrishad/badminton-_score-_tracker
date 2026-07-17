from django.urls import path

from .views import (
    PlayerCreateView,
    PlayerDeleteView,
    PlayerDetailView,
    PlayerListView,
    PlayerUpdateView,
    ProfileView,
)

urlpatterns = [
    path("", PlayerListView.as_view(), name="player-list"),
    path("add/", PlayerCreateView.as_view(), name="player-add"),
    path("<int:pk>/", PlayerDetailView.as_view(), name="player-detail"),
    path("<int:pk>/edit/", PlayerUpdateView.as_view(), name="player-edit"),
    path("<int:pk>/delete/", PlayerDeleteView.as_view(), name="player-delete"),
    path("me/profile/", ProfileView.as_view(), name="profile"),
]
