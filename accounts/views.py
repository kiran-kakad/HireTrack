from jobs.models import Job
from applications.models import Application
from django.db.models import Count, Q
from django.http import FileResponse
from pathlib import Path
from rest_framework.parsers import MultiPartParser, FormParser
from django.db import transaction
from .permissions import IsStudent, IsRecruiter
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.exceptions import TokenError

from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    ResumeUploadSerializer
)

from .throttles import (
    LoginRateThrottle,
    RegisterRateThrottle,
    TokenRefreshRateThrottle
)


# User registration API

class RegisterView(APIView):

    permission_classes = [AllowAny]

    throttle_classes = [RegisterRateThrottle]

    def post(self, request):

        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():

            user = serializer.save()

            return Response({
                "message": "Registration successful!",
                "username": user.username,
                "email": user.email
            }, status=status.HTTP_201_CREATED)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# User login API

class LoginView(APIView):

    permission_classes = [AllowAny]

    throttle_classes = [LoginRateThrottle]

    def post(self, request):

        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():

            user = serializer.validated_data['user']

            refresh = RefreshToken.for_user(user)

            return Response({
                "message": "Login successful!",
                "username": user.username,
                "email": user.email,
                "refresh": str(refresh),
                "access": str(refresh.access_token)
            }, status=status.HTTP_200_OK)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# JWT token refresh API

class SecureTokenRefreshView(TokenRefreshView):

    throttle_classes = [TokenRefreshRateThrottle]


# User profile API

class ProfileView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        return Response({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.profile.role
        }, status=status.HTTP_200_OK)


# Student dashboard API

class StudentDashboardView(APIView):

    permission_classes = [IsStudent]

    def get(self, request):

        user = request.user

        applications = Application.objects.filter(
            student=user
        )

        statistics = applications.aggregate(

            total_applications=Count('id'),

            pending=Count(
                'id',
                filter=Q(status='pending')
            ),

            shortlisted=Count(
                'id',
                filter=Q(status='shortlisted')
            ),

            selected=Count(
                'id',
                filter=Q(status='selected')
            ),

            rejected=Count(
                'id',
                filter=Q(status='rejected')
            )
        )

        return Response({
            "username": user.username,
            "statistics": statistics,
            "has_resume": bool(user.profile.resume)
        }, status=status.HTTP_200_OK)


# Recruiter dashboard API

class RecruiterDashboardView(APIView):

    permission_classes = [IsRecruiter]

    def get(self, request):

        user = request.user

        jobs = Job.objects.filter(
            recruiter=user
        )

        job_statistics = jobs.aggregate(

            total_jobs=Count('id'),

            active_jobs=Count(
                'id',
                filter=Q(is_active=True)
            ),

            inactive_jobs=Count(
                'id',
                filter=Q(is_active=False)
            )
        )

        applications = Application.objects.filter(
            job__recruiter=user
        )

        application_statistics = applications.aggregate(

            total_applications=Count('id'),

            pending=Count(
                'id',
                filter=Q(status='pending')
            ),

            shortlisted=Count(
                'id',
                filter=Q(status='shortlisted')
            ),

            selected=Count(
                'id',
                filter=Q(status='selected')
            ),

            rejected=Count(
                'id',
                filter=Q(status='rejected')
            )
        )

        return Response({
            "username": user.username,
            "job_statistics": job_statistics,
            "application_statistics": application_statistics
        }, status=status.HTTP_200_OK)


# Resume upload API

class ResumeUploadView(APIView):

    permission_classes = [IsStudent]

    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):

        profile = request.user.profile

        serializer = ResumeUploadSerializer(
            profile,
            data=request.data
        )

        if serializer.is_valid():

            old_resume = profile.resume.name
            storage = profile.resume.storage

            with transaction.atomic():

                serializer.save()

                new_resume = profile.resume.name

                if old_resume and old_resume != new_resume:

                    transaction.on_commit(
                        lambda: storage.delete(old_resume),
                        robust=True
                    )

            return Response({
                "message": "Resume uploaded successfully!",
                "has_resume": True
            }, status=status.HTTP_200_OK)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# Resume download API

class ResumeDownloadView(APIView):

    permission_classes = [IsStudent]

    def get(self, request):

        profile = request.user.profile

        if not profile.resume:

            return Response({
                "detail": "No resume uploaded."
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

# Secure logout API

class LogoutView(APIView):

    permission_classes = [AllowAny]

    authentication_classes = []

    def post(self, request):

        refresh_token = request.data.get('refresh')

        if not isinstance(refresh_token, str) or not refresh_token:

            return Response({
                "detail": "Refresh token is required."
            }, status=status.HTTP_400_BAD_REQUEST)

        try:

            token = RefreshToken(refresh_token)

            token.blacklist()

            return Response({
                "message": "Logout successful!"
            }, status=status.HTTP_200_OK)

        except TokenError:

            return Response({
                "detail": "Invalid or expired refresh token."
            }, status=status.HTTP_400_BAD_REQUEST)