from django.db.models.deletion import ProtectedError
from rest_framework.exceptions import APIException
from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from accounts.permissions import IsRecruiter
from .models import Job
from .serializers import JobSerializer
from .permissions import IsJobOwner


class JobCreateView(generics.CreateAPIView):

    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [IsRecruiter]

    def perform_create(self, serializer):
        serializer.save(recruiter=self.request.user)


class JobListView(generics.ListAPIView):

    queryset = Job.objects.filter(
        is_active=True
    ).select_related('recruiter').order_by('-created_at')

    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter
    ]

    search_fields = [
        'title',
        'company',
        'description',
        'skills'
    ]

    filterset_fields = [
        'location',
        'job_type',
        'company'
    ]

    ordering_fields = [
        'created_at',
        'title'
    ]


class JobDetailView(generics.RetrieveAPIView):

    queryset = Job.objects.filter(
        is_active=True
    ).select_related('recruiter')

    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated]


class JobUpdateView(generics.UpdateAPIView):

    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [IsRecruiter, IsJobOwner]

class JobDeletionConflict(APIException):

    status_code = 409

    default_detail = (
        "This job cannot be deleted because "
        "it has existing applications. "
        "Deactivate the job instead."
    )

    default_code = 'job_has_applications'

class JobDeleteView(generics.DestroyAPIView):

    queryset = Job.objects.all()

    serializer_class = JobSerializer

    permission_classes = [IsRecruiter, IsJobOwner]

    def perform_destroy(self, instance):

        try:
            instance.delete()

        except ProtectedError:
            raise JobDeletionConflict()

class MyJobsView(generics.ListAPIView):

    serializer_class = JobSerializer
    permission_classes = [IsRecruiter]

    def get_queryset(self):
        return Job.objects.filter(
            recruiter=self.request.user
        ).select_related('recruiter').order_by('-created_at')