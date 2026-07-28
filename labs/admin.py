from django.contrib import admin
from .models import Submission


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("user", "module", "passed", "created_at")
    list_filter = ("module", "passed")
    readonly_fields = ("created_at",)
