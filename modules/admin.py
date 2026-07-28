from django.contrib import admin
from .models import Module


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("title", "type", "order")
    prepopulated_fields = {"slug": ("title",)}
