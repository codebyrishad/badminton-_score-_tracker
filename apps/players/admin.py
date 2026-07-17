from django.contrib import admin

from .models import Player


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("display_name", "user", "is_active", "joined_date")
    search_fields = ("nickname", "user__username", "user__email")
    list_filter = ("user__is_active", "joined_date")
