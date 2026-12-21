from django.contrib.auth.models import User
from django.core.cache import cache

from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Profile
from jobs.models import Job
from applications.models import Application


class DashboardTests(APITestCase):

    def setUp(self):

        cache.clear()
        self.addCleanup(cache.clear)

        # Create student

        self.student = User.objects.create_user(
            username='dashboardstudent',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.student,
            role='student'
        )

        # Create another student

        self.other_student = User.objects.create_user(
            username='otherstudent',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.other_student,
            role='student'
        )

        # Create recruiter

        self.recruiter = User.objects.create_user(
            username='dashboardrecruiter',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.recruiter,
            role='recruiter'
        )

        # Create another recruiter

        self.other_recruiter = User.objects.create_user(
            username='otherrecruiter',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.other_recruiter,
            role='recruiter'
        )

        # Create sample jobs

        self.job1 = self.create_job(
            'Python Developer'
        )

        self.job2 = self.create_job(
            'Java Developer'
        )

        self.job3 = self.create_job(
            'Software Engineer'
        )

        self.job4 = self.create_job(
            'Backend Developer',
            is_active=False
        )

        # Create applications with different statuses

        Application.objects.create(
            student=self.student,
            job=self.job1,
            status='pending'
        )

        Application.objects.create(
            student=self.student,
            job=self.job2,
            status='shortlisted'
        )

        Application.objects.create(
            student=self.student,
            job=self.job3,
            status='selected'
        )

        Application.objects.create(
            student=self.student,
            job=self.job4,
            status='rejected'
        )

        self.student_url = '/api/student/dashboard/'

        self.recruiter_url = '/api/recruiter/dashboard/'


    # Helper function to create jobs

    def create_job(self, title, is_active=True):

        return Job.objects.create(
            recruiter=self.recruiter,
            title=title,
            company='Tech Solutions',
            description='Software development.',
            location='Pune',
            salary='5-8 LPA',
            skills='Python, SQL',
            job_type='full_time',
            is_active=is_active
        )


    # Test 1: Student dashboard access

    def test_student_dashboard_access(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            self.student_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data['username'],
            self.student.username
        )


    # Test 2: Student application statistics

    def test_student_application_statistics(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            self.student_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        statistics = response.data['statistics']

        self.assertEqual(
            statistics['total_applications'], 4
        )

        self.assertEqual(
            statistics['pending'], 1
        )

        self.assertEqual(
            statistics['shortlisted'], 1
        )

        self.assertEqual(
            statistics['selected'], 1
        )

        self.assertEqual(
            statistics['rejected'], 1
        )


    # Test 3: Student without applications

    def test_student_without_applications(self):

        self.client.force_authenticate(
            user=self.other_student
        )

        response = self.client.get(
            self.student_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        statistics = response.data['statistics']

        self.assertEqual(
            statistics['total_applications'], 0
        )

        self.assertEqual(
            statistics['pending'], 0
        )

        self.assertEqual(
            statistics['shortlisted'], 0
        )

        self.assertEqual(
            statistics['selected'], 0
        )

        self.assertEqual(
            statistics['rejected'], 0
        )


    # Test 4: Student resume status

    def test_student_resume_status(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            self.student_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertFalse(
            response.data['has_resume']
        )


    # Test 5: Recruiter cannot access student dashboard

    def test_recruiter_cannot_access_student_dashboard(self):

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.get(
            self.student_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )


    # Test 6: Guest cannot access student dashboard

    def test_guest_cannot_access_student_dashboard(self):

        response = self.client.get(
            self.student_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


    # Test 7: Recruiter dashboard access

    def test_recruiter_dashboard_access(self):

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.get(
            self.recruiter_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data['username'],
            self.recruiter.username
        )


    # Test 8: Recruiter job statistics

    def test_recruiter_job_statistics(self):

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.get(
            self.recruiter_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        statistics = response.data['job_statistics']

        self.assertEqual(
            statistics['total_jobs'], 4
        )

        self.assertEqual(
            statistics['active_jobs'], 3
        )

        self.assertEqual(
            statistics['inactive_jobs'], 1
        )


    # Test 9: Recruiter application statistics

    def test_recruiter_application_statistics(self):

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.get(
            self.recruiter_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        statistics = response.data[
            'application_statistics'
        ]

        self.assertEqual(
            statistics['total_applications'], 4
        )

        self.assertEqual(
            statistics['pending'], 1
        )

        self.assertEqual(
            statistics['shortlisted'], 1
        )

        self.assertEqual(
            statistics['selected'], 1
        )

        self.assertEqual(
            statistics['rejected'], 1
        )


    # Test 10: Recruiter without jobs

    def test_recruiter_without_jobs(self):

        self.client.force_authenticate(
            user=self.other_recruiter
        )

        response = self.client.get(
            self.recruiter_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        job_statistics = response.data[
            'job_statistics'
        ]

        application_statistics = response.data[
            'application_statistics'
        ]

        self.assertEqual(
            job_statistics['total_jobs'], 0
        )

        self.assertEqual(
            job_statistics['active_jobs'], 0
        )

        self.assertEqual(
            job_statistics['inactive_jobs'], 0
        )

        self.assertEqual(
            application_statistics['total_applications'], 0
        )


    # Test 11: Student cannot access recruiter dashboard

    def test_student_cannot_access_recruiter_dashboard(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            self.recruiter_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )


    # Test 12: Guest cannot access recruiter dashboard

    def test_guest_cannot_access_recruiter_dashboard(self):

        response = self.client.get(
            self.recruiter_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )