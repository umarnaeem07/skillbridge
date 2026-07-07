from django.contrib.auth.base_user import BaseUserManager
from django.db import transaction



class UserManager(BaseUserManager):

    def create_user(
        self,
        email,
        password=None,
        **extra_fields
    ):
        from accounts.models.worker_profile import WorkerProfile


        if not email:
            raise ValueError(
                "Email is required."
            )

        email = self.normalize_email(email)

        with transaction.atomic():

            user = self.model(
                email=email,
                **extra_fields
            )

            user.set_password(password)

            user.save(
                using=self._db
            )

            if user.role == user.Role.WORKER:
                WorkerProfile.objects.create(
                    user=user
                )

        return user

    def create_superuser(
        self,
        email,
        password=None,
        **extra_fields
    ):

        extra_fields.setdefault(
            "is_staff",
            True
        )

        extra_fields.setdefault(
            "is_superuser",
            True
        )

        extra_fields.setdefault(
            "is_active",
            True
        )

        extra_fields.setdefault(
            "role",
            "ADMIN"
        )

        if extra_fields.get("is_staff") is not True:
            raise ValueError(
                "Superuser must have is_staff=True."
            )

        if extra_fields.get("is_superuser") is not True:
            raise ValueError(
                "Superuser must have is_superuser=True."
            )

        return self.create_user(
            email,
            password,
            **extra_fields
        )