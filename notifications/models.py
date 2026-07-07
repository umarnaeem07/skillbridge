from django.db import models

from accounts.models import User


class Notification(models.Model):

    class Type(models.TextChoices):
        APPLICATION = "APPLICATION", "Application"
        JOB = "JOB", "Job"
        PAYMENT = "PAYMENT", "Payment"
        REVIEW = "REVIEW", "Review"

    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    title = models.CharField(
        max_length=255,
    )

    message = models.TextField()

    notification_type = models.CharField(
        max_length=20,
        choices=Type.choices,
    )

    is_read = models.BooleanField(
        default=False,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = [
            "-created_at",
        ]

    def __str__(self):
        return self.title