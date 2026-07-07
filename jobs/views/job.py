from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsCustomer
from jobs.serializers.job import JobSerializer


class CreateJobView(APIView):

    permission_classes = (
        IsAuthenticated,
        IsCustomer,
    )

    def post(self, request):

        serializer = JobSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        job = serializer.save(
            customer=request.user
        )

        return Response(
            JobSerializer(job).data,
            status=status.HTTP_201_CREATED,
        )