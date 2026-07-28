from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "role", "is_staff", "date_joined")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("ART-Hub role", {"fields": ("role",)}),
    )


admin.site.register(User, UserAdmin)
