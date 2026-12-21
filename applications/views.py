from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import FileResponse
from pathlib import Path
from django.db import IntegrityError, transaction
from rest_framework import generics, serializers
from accounts.permissions import IsStudent, IsRecruiter
from .models import Application
from .serializers import (
    ApplicationSerializer,
    ApplicationStatusSerializer
)
from django.shortcuts import get_object_or_404
from jobs.models import Job


class ApplicationCreateView(generics.CreateAPIView):

    queryset = Application.objects.all()
    serializer_class = ApplicationSerializer
    permission_classes = [IsStudent]

    def perform_create(self, serializer):

        try:
            with transaction.atomic():
                serializer.save(student=self.request.user)

        except IntegrityError:
            if Application.objects.filter(
                student=self.request.user,
                job=serializer.validated_data['job']
            ).exists():
                raise serializers.ValidationError(
                    "You have already applied for this job."
                )

            raise

class MyApplicationsView(generics.ListAPIView):

    serializer_class = ApplicationSerializer

    permission_classes = [IsStudent]

    def get_queryset(self):

        return Application.objects.filter(
            student=self.request.user
        ).select_related(
            'student',
            'job'
        ).order_by('-applied_at')

class JobApplicantsView(generics.ListAPIView):

    serializer_class = ApplicationSerializer

    permission_classes = [IsRecruiter]

    def get_queryset(self):

        job = get_object_or_404(
            Job,
            id=self.kwargs['job_id'],
            recruiter=self.request.user
        )

        return Application.objects.filter(
            job=job
        ).select_related(
            'student',
            'job'
        ).order_by('-applied_at')

class ApplicationStatusUpdateView(generics.UpdateAPIView):

    serializer_class = ApplicationStatusSerializer

    permission_classes = [IsRecruiter]

    http_method_names = ['patch', 'options']

    def get_queryset(self):

        return Application.objects.filter(
            job__recruiter=self.request.user
        ).select_for_update()

    @transaction.atomic
    def patch(self, request, *args, **kwargs):

        return super().patch(request, *args, **kwargs)

class ApplicantResumeDownloadView(APIView):

    permission_classes = [IsRecruiter]

    def get(self, request, pk):

        application = get_object_or_404(
            Application.objects.select_related(
                'student__profile',
                'job'
            ),
            pk=pk,
            job__recruiter=request.user
        )

        profile = getattr(
            application.student,
            'profile',
            None
        )

        if not profile or not profile.resume:
            return Response({
                "detail": "Student has not uploaded a resume."
            }, status=status.HTTP_404_NOT_FOUND)

        try:
            resume_file = profile.resume.open('rb')

        except FileNotFoundError:
            return Response({
                "detail": "Resume file not found."
            }, status=status.HTTP_404_NOT_FOUND)

        return FileResponse(
            resume_file,
            as_attachment=True,
            filename=Path(profile.resume.name).name,
            content_type='application/pdf'
        )