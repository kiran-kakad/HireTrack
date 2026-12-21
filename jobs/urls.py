from django.urls import path
from .views import (
    JobCreateView,
    JobListView,
    JobDetailView,
    JobUpdateView,
    JobDeleteView,
    MyJobsView
)

urlpatterns = [
    path('create/', JobCreateView.as_view(), name='job_create'),
    path('', JobListView.as_view(), name='job_list'),
    path('my-jobs/', MyJobsView.as_view(), name='my_jobs'),
    path('<int:pk>/', JobDetailView.as_view(), name='job_detail'),
    path('<int:pk>/update/', JobUpdateView.as_view(), name='job_update'),
    path('<int:pk>/delete/', JobDeleteView.as_view(), name='job_delete'),
]