from django.shortcuts import render


def home_view(request):
    return render(request, 'frontend/home.html')


def login_view(request):
    return render(request, 'frontend/login.html')


def register_view(request):
    return render(request, 'frontend/register.html')

def student_dashboard_view(request):
    return render(request, 'frontend/student_dashboard.html')


def recruiter_dashboard_view(request):
    return render(request, 'frontend/recruiter_dashboard.html')

def find_jobs_view(request):
    return render(request, 'frontend/find_jobs.html')

def my_applications_view(request):
    return render(request, 'frontend/my_applications.html')

def my_resume_view(request):
    return render(request, 'frontend/my_resume.html')

def create_job_view(request):
    return render(request, 'frontend/create_job.html')

def my_jobs_view(request):
    return render(request, 'frontend/my_jobs.html')

def applicants_view(request):
    return render(request, 'frontend/applicants.html')