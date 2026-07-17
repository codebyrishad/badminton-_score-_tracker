from django.contrib.auth import authenticate, get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.players.models import Player


class EmailAuthTests(TestCase):
    def test_register_creates_user_and_player_with_email(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "newplayer@example.com",
                "nickname": "New Player",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )

        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(email="newplayer@example.com")
        self.assertEqual(user.role, user.Role.PLAYER)
        self.assertTrue(Player.objects.filter(user=user).exists())
        self.assertTrue(authenticate(username="newplayer@example.com", password="StrongPass123!"))
