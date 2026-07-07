# payments/urls.py

from django.urls import path

from .views import (
    CreateCheckoutSessionAPIView,
    StripeWebhookAPIView,
)

urlpatterns = [
    path(
        "create-checkout-session/",
        CreateCheckoutSessionAPIView.as_view(),
        name="create-checkout-session",
    ),

    path(
        "payments/webhook/",
        StripeWebhookAPIView.as_view(),
        name="stripe-webhook",
    ),
]