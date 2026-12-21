from django.urls import path

from .views import (
    ApplicationCreateView,
    MyApplicationsView,
    JobApplicantsView,
    ApplicationStatusUpdateView,
    ApplicantResumeDownloadView
)


urlpatterns = [
    path(
        'apply/',
        ApplicationCreateView.as_view(),
        name='apply_job'
    ),

    path(
        'my-applications/',
        MyApplicationsView.as_view(),
        name='my_applications'
    ),

    path(
        'job/<int:job_id>/applicants/',
        JobApplicantsView.as_view(),
        name='job_applicants'
    ),

    path(
        '<int:pk>/status/',
        ApplicationStatusUpdateView.as_view(),
        name='application_status_update'
    ),

    path(
        '<int:pk>/resume/',
        ApplicantResumeDownloadView.as_view(),
        name='applicant_resume_download'
    ),
]