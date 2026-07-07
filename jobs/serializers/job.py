from rest_framework import serializers

from jobs.models import Job


class JobSerializer(serializers.ModelSerializer):

    class Meta:
        model = Job
        fields = (
            "id",
            "skill",
            "title",
            "description",
            "budget",
            "location",
            "status",
            "created_at",
        )

        read_only_fields = (
            "id",
            "status",
            "created_at",
        )

    def validate_budget(self, value):

        if value <= 0:
            raise serializers.ValidationError(
                "Budget must be greater than zero."
            )

        return value