from django.http import HttpResponse
import stripe

from django.conf import settings

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated , AllowAny
from rest_framework.response import Response
from rest_framework import status

from accounts.permissions import IsCustomer

from jobs.models import Job
from notifications.models import Notification
from notifications.models import Notification
from notifications.services import create_notification
from payments.models import Payment
from payments.serializers import (
    CreateCheckoutSessionSerializer,
)


stripe.api_key = settings.STRIPE_SECRET_KEY


class CreateCheckoutSessionAPIView(APIView):

    permission_classes = (
        IsAuthenticated,
        IsCustomer,
    )

    def post(self, request):

        serializer = CreateCheckoutSessionSerializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        job_id = serializer.validated_data["job_id"]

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

        if job.customer != request.user:

            return Response(
                {
                    "detail": "You are not authorized to create a checkout session for this job."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if job.status != Job.Status.WORK_COMPLETED:

            return Response(
                {
                    "detail": "Payment can only be made after the worker completes the job."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if hasattr(job, "payment"):

            return Response(
                {
                    "detail": "Payment already exists for this job."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment = Payment.objects.create(
            job=job,
            customer=request.user,
            amount=job.budget,
        )

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=[
                "card",
            ],
            mode="payment",
            line_items=[
                {
                    "price_data": {
                        "currency": "pkr",
                        "product_data": {
                            "name": job.title,
                        },
                        "unit_amount": int(
                            payment.amount * 100
                        ),
                    },
                    "quantity": 1,
                }
            ],
            metadata={
                "payment_id": payment.id,
                "job_id": job.id,
            },
            success_url="http://localhost:3000/payment-success",
            cancel_url="http://localhost:3000/payment-cancelled",
        )

        payment.stripe_checkout_session_id = checkout_session.id

        payment.save(
            update_fields=[
                "stripe_checkout_session_id",
            ]
        )
        create_notification(
            recipient=job.assigned_worker,
            title="Payment Received",
            message=f"Payment received for job: {job.title}",
            notification_type=Notification.Type.PAYMENT,
        )

        return Response(
            {
                "checkout_url": checkout_session.url,
            },
            status=status.HTTP_200_OK,
        )

stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeWebhookAPIView(APIView):

    permission_classes = (
        AllowAny,
    )

    authentication_classes = []

    def post(self, request):

        payload = request.body

        signature = request.META.get(
            "HTTP_STRIPE_SIGNATURE"
        )

        try:

            event = stripe.Webhook.construct_event(
                payload,
                signature,
                settings.STRIPE_WEBHOOK_SECRET,
            )

        except ValueError:
            # Invalid JSON payload
            return HttpResponse(
                status=400,
            )

        except stripe.error.SignatureVerificationError:
            # Invalid Stripe signature
            return HttpResponse(
                status=400,
            )

        event_type = event["type"]

        if event_type == "checkout.session.completed":

            session = event["data"]["object"]

            payment_id = session["metadata"]["payment_id"]

            try:

                payment = Payment.objects.select_related(
                    "job"
                ).get(
                    pk=payment_id,
                )

            except Payment.DoesNotExist:

                return HttpResponse(
                    status=404,
                )

            # Prevent duplicate webhook processing
            if payment.status == Payment.Status.SUCCESS:

                return HttpResponse(
                    status=200,
                )

            payment.status = Payment.Status.SUCCESS

            payment.save(
                update_fields=[
                    "status",
                ]
            )

            job = payment.job

            job.status = Job.Status.PAID

            job.save(
                update_fields=[
                    "status",
                ]
            )

        return HttpResponse(
            status=200,
        )