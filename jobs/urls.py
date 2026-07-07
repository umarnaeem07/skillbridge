from django.urls import path

from jobs.views.application import ApplyJobView, AcceptApplicationAPIView, CancelJobAPIView, CompleteJobAPIView
from jobs.views.job import CreateJobView

urlpatterns = [
    path(
        "jobs/",
        CreateJobView.as_view(),
        name="create-job",
    ),
    path(
        "jobs/<int:job_id>/apply/",
        ApplyJobView.as_view(),
        name="apply-job",
    ),
    path(
        "applications/<int:application_id>/accept/",
        AcceptApplicationAPIView.as_view(),
        name="accept-application",
    ),
    path(
        "jobs/<int:job_id>/complete/",
        CompleteJobAPIView.as_view(),
        name="complete-job",
    ),
    path(
        "jobs/<int:job_id>/cancel/",
        CancelJobAPIView.as_view(),
        name="cancel-job",
    ),
]