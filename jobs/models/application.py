from django.db import models

from accounts.models import User
from jobs.models import Job


class Application(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACCEPTED = "ACCEPTED", "Accepted"
        REJECTED = "REJECTED", "Rejected"
        CANCELLED = "CANCELLED", "Cancelled"

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name="applications",
    )

    worker = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="applications",
    )

    cover_message = models.TextField(
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "job",
                    "worker",
                ],
                name="unique_worker_application",
            )
        ]

    def __str__(self):
        return (
            f"{self.worker.email} -> {self.job.title}"
        )