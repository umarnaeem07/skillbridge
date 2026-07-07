from rest_framework import serializers


class CreateCheckoutSessionSerializer(serializers.Serializer):

    job_id = serializers.IntegerField()