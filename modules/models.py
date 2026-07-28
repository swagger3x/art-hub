from django.db import models


class Module(models.Model):
    class Type(models.TextChoices):
        AWARENESS = "awareness", "AI security awareness"
        INJECTION = "injection", "Prompt injection lab"
        ADVERSARIAL_ML = "adversarial_ml", "Adversarial ML lab"

    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=Type.choices)
    order = models.PositiveIntegerField(default=0)
    lesson_content = models.TextField(
        blank=True, help_text="Lesson copy shown before the lab."
    )

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title
