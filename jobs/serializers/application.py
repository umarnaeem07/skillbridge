from rest_framework import serializers

from jobs.models import Application, job, job


class ApplicationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Application

        fields = (
            "id",
            "cover_message",
            "status",
            "created_at",
        )

        read_only_fields = (
            "id",
            "status",
            "created_at",
        )

  