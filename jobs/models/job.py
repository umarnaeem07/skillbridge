from django.db import models

from accounts.models import User, Skill


class Job(models.Model):

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        ASSIGNED = "ASSIGNED", "Assigned"
        WORK_COMPLETED = "WORK_COMPLETED", "Work Completed"
        PAID = "PAID", "Paid"
        CANCELLED = "CANCELLED", "Cancelled"

    customer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="jobs",
    )
    # assigned_worker = models.ForeignKey(
    #     User,
    #     on_delete=models.PROTECT,
    #     related_name="assigned_jobs",
    #     null=True,
    #     blank=True,
    # )
    assigned_worker = models.ForeignKey(
    User,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="assigned_jobs",
)

    skill = models.ForeignKey(
        Skill,
        on_delete=models.PROTECT,
        related_name="jobs",
    )

    title = models.CharField(
        max_length=255,
    )

    description = models.TextField()

    budget = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    location = models.CharField(
        max_length=255,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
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
        return self.title