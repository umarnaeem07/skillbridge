from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsWorker
from jobs.models import Job, job
from jobs.serializers.application import ApplicationSerializer
from django.db import transaction

from rest_framework import status

from accounts.permissions import IsCustomer

from jobs.models import Application
from notifications.services import create_notification
from notifications.models import Notification

class ApplyJobView(APIView):

    permission_classes = (
        IsAuthenticated,
        IsWorker,
    )

    def post(
        self,
        request,
        job_id,
    ):
        

        try:
            job = Job.objects.get(
                pk=job_id,
            )

        except Job.DoesNotExist:
            return Response(
                {
                    "detail": "Job not found."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = ApplicationSerializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )
        if job.applications.filter(worker=request.user).exists():
            return Response(
                {
                    "detail": "You have already applied for this job."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        application = serializer.save(
            job=job,
            worker=request.user,
        )

        # Create notification for the customer
        create_notification(
            recipient=job.customer,
            title="New Job Application",
            message=(
                f"{request.user.first_name} {request.user.last_name} "
                f"applied for '{job.title}'."
            ),
            notification_type=Notification.Type.APPLICATION,
        )
        

        return Response(
            ApplicationSerializer(application).data,
            status=status.HTTP_201_CREATED,
        )
    


class AcceptApplicationAPIView(APIView):

    permission_classes = (
        IsAuthenticated,
        IsCustomer,
    )

    def post(
        self,
        request,
        application_id,
    ):

        try:
            application = (
                Application.objects
                .select_related(
                    "job",
                    "worker",
                )
                .get(
                    id=application_id,
                )
            )

        except Application.DoesNotExist:

            return Response(
                {
                    "detail": "Application not found."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # Only the customer who owns the job can accept
        if application.job.customer != request.user:

            return Response(
                {
                    "detail": "You are not allowed to accept this application."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # Job must still be open
        if application.job.status != Job.Status.OPEN:

            return Response(
                {
                    "detail": "This job is no longer open."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Application must still be pending
        if application.status != Application.Status.PENDING:

            return Response(
                {
                    "detail": "This application has already been processed."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():

            # Accept selected application
            application.status = Application.Status.ACCEPTED
            application.save()

            # Reject all remaining applications
            (
                Application.objects
                .filter(
                    job=application.job,
                )
                .exclude(
                    id=application.id,
                )
                .update(
                    status=Application.Status.REJECTED,
                )
            )

            # Update job
            application.job.status = Job.Status.ASSIGNED
            application.job.assigned_worker = application.worker
            application.job.save()

        # Create notification for the worker
        create_notification(
            recipient=application.worker,
            title="Application Accepted",
            message=f"Your application for '{application.job.title}' has been accepted.",
            notification_type=Notification.Type.APPLICATION,
        )

        return Response(
            {
                "message": "Application accepted successfully."
            },
            status=status.HTTP_200_OK,
        )
    
class CompleteJobAPIView(APIView):

    permission_classes = (
        IsAuthenticated,
        IsWorker,
    )

    def post(
        self,
        request,
        job_id,
    ):

        try:
            job = (
                Job.objects
                .select_related(
                    "assigned_worker",
                )
                .get(
                    id=job_id,
                )
            )

        except Job.DoesNotExist:

            return Response(
                {
                    "detail": "Job not found."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if job.assigned_worker != request.user:

            return Response(
                {
                    "detail": "You are not assigned to this job."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if job.status != Job.Status.ASSIGNED:

            return Response(
                {
                    "detail": "Only assigned jobs can be completed."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        job.status = Job.Status.WORK_COMPLETED

        job.save(
            update_fields=[
                "status",
            ]
        )

        return Response(
            {
                "message": "Job marked as completed."
            },
            status=status.HTTP_200_OK,
        )
    
class CancelJobAPIView(APIView):

    permission_classes = (
        IsAuthenticated,
        IsCustomer,
    )

    def post(
        self,
        request,
        job_id,
    ):

        try:

            job = Job.objects.get(
                id=job_id,
            )

        except Job.DoesNotExist:

            return Response(
                {
                    "detail": "Job not found."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # Ownership check
        if job.customer != request.user:

            return Response(
                {
                    "detail": "You cannot cancel this job."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # Business rule
        if job.status not in (
            Job.Status.OPEN,
            Job.Status.ASSIGNED,
        ):

            return Response(
                {
                    "detail": "This job cannot be cancelled."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():

            # Update job
            job.status = Job.Status.CANCELLED

            job.save(
                update_fields=[
                    "status",
                ]
            )

            # Cancel accepted application
            Application.objects.filter(
                job=job,
                status=Application.Status.ACCEPTED,
            ).update(
                status=Application.Status.CANCELLED,
            )

            # Reject remaining pending applications
            Application.objects.filter(
                job=job,
                status=Application.Status.PENDING,
            ).update(
                status=Application.Status.REJECTED,
            )

            # Create notification for the worker
        if job.assigned_worker:
                create_notification(
                    recipient=job.assigned_worker,
                    title="Job Cancelled",
                    message=f"The job '{job.title}' has been cancelled by the customer.",
                    notification_type=Notification.Type.JOB,
                )

        return Response(
            {
                "message": "Job cancelled successfully."
            },
            status=status.HTTP_200_OK,
        )