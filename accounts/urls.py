from django.urls import path

from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    ProfileView,
    StudentDashboardView,
    RecruiterDashboardView,
    ResumeUploadView,
    ResumeDownloadView,
    SecureTokenRefreshView
)


urlpatterns = [

    path(
        'register/',
        RegisterView.as_view(),
        name='register'
    ),

    path(
        'login/',
        LoginView.as_view(),
        name='login'
    ),

    path(
        'logout/',
        LogoutView.as_view(),
        name='logout'
    ),

    path(
        'token/refresh/',
        SecureTokenRefreshView.as_view(),
        name='token_refresh'
    ),

    path(
        'profile/',
        ProfileView.as_view(),
        name='profile'
    ),

    path(
        'student/dashboard/',
        StudentDashboardView.as_view(),
        name='student_dashboard'
    ),

    path(
        'recruiter/dashboard/',
        RecruiterDashboardView.as_view(),
        name='recruiter_dashboard'
    ),

    path(
        'resume/upload/',
        ResumeUploadView.as_view(),
        name='resume_upload'
    ),

    path(
        'resume/download/',
        ResumeDownloadView.as_view(),
        name='resume_download'
    ),

]