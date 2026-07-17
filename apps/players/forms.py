from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from .models import Player

User = get_user_model()


class PlayerForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(
        widget=forms.PasswordInput,
        required=False,
        help_text="Required for new players. Leave blank to keep the current password.",
    )
    nickname = forms.CharField(max_length=80, required=False)
    profile_image = forms.FileField(required=False)
    is_active = forms.BooleanField(required=False, initial=True)

    def __init__(self, *args, player=None, **kwargs):
        self.player = player
        super().__init__(*args, **kwargs)
        if player:
            self.fields["username"].initial = player.user.username
            self.fields["email"].initial = player.user.email
            self.fields["nickname"].initial = player.nickname
            self.fields["is_active"].initial = player.user.is_active
        else:
            self.fields["password"].required = True

        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["is_active"].widget.attrs["class"] = "form-check-input"

    def clean_username(self):
        username = self.cleaned_data["username"]
        qs = User.objects.filter(username__iexact=username)
        if self.player:
            qs = qs.exclude(pk=self.player.user_id)
        if qs.exists():
            raise forms.ValidationError("A user with this username already exists.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"]
        qs = User.objects.filter(email__iexact=email)
        if self.player:
            qs = qs.exclude(pk=self.player.user_id)
        if qs.exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def clean_password(self):
        password = self.cleaned_data.get("password")
        if password:
            validate_password(password)
        return password

    def save(self):
        data = self.cleaned_data
        if self.player:
            user = self.player.user
            player = self.player
        else:
            user = User(role=User.Role.PLAYER)
            player = Player(user=user)

        user.username = data["username"]
        user.email = data["email"]
        user.is_active = data["is_active"]
        if data.get("password"):
            user.set_password(data["password"])
        user.save()

        player.nickname = data.get("nickname", "")
        if data.get("profile_image"):
            player.profile_image = data["profile_image"]
        player.save()
        return player

