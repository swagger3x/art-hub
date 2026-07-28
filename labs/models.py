from django.conf import settings
from django.db import models
from modules.models import Module


class Submission(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="submissions"
    )
    module = models.ForeignKey(
        Module, on_delete=models.CASCADE, related_name="submissions"
    )
    input_data = models.TextField(blank=True)
    matched_rule = models.CharField(max_length=100, blank=True, null=True)
    output_shown = models.TextField(blank=True)
    passed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} / {self.module} / {'pass' if self.passed else 'fail'}"
