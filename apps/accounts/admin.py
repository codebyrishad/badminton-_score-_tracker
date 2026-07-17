from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "is_active", "created_at")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("username", "email")
    fieldsets = UserAdmin.fieldsets + (
        ("Badminton Tracker", {"fields": ("role", "created_at")}),
    )
    readonly_fields = ("created_at",)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Badminton Tracker", {"fields": ("email", "role")}),
    )
