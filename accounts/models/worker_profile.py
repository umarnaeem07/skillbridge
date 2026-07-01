from django.db import models

from .user import User
from .skill import Skill


class WorkerProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="worker_profile",
    )

    skills = models.ManyToManyField(
        Skill,
        related_name="workers",
        blank=True,
    )

    bio = models.TextField(
        blank=True,
    )

    experience = models.PositiveIntegerField(
        default=0,
        help_text="Years of experience",
    )

    is_available = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} - Worker Profile"