from django.urls import path
from . import views

app_name = 'frontend'

urlpatterns = [
    path(
    'student/jobs/',
    views.find_jobs_view,
    name='find_jobs'
),
    path('', views.home_view, name='home'),

    path('login/', views.login_view, name='login'),

    path('register/', views.register_view, name='register'),

    path(
        'student/dashboard/',
        views.student_dashboard_view,
        name='student_dashboard'
    ),

    path(
        'recruiter/dashboard/',
        views.recruiter_dashboard_view,
        name='recruiter_dashboard'
    ),

    path(
    'student/applications/',
    views.my_applications_view,
    name='my_applications'
),

    path(
    'student/resume/',
    views.my_resume_view,
    name='my_resume'
),
    path(
    'recruiter/jobs/create/',
    views.create_job_view,
    name='create_job'
),
    path(
    'recruiter/jobs/',
    views.my_jobs_view,
    name='my_jobs'
),
    path(
    'recruiter/applicants/',
    views.applicants_view,
    name='applicants'
),
]