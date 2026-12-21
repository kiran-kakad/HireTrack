from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Profile
from .models import Job


class JobTests(APITestCase):

    def setUp(self):

        cache.clear()
        self.addCleanup(cache.clear)

        # Create recruiter

        self.recruiter = User.objects.create_user(
            username='testrecruiter',
            email='recruiter@example.com',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.recruiter,
            role='recruiter'
        )

        # Create another recruiter

        self.other_recruiter = User.objects.create_user(
            username='otherrecruiter',
            email='other@example.com',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.other_recruiter,
            role='recruiter'
        )

        # Create student

        self.student = User.objects.create_user(
            username='teststudent',
            email='student@example.com',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.student,
            role='student'
        )

        # Sample job data

        self.job_data = {
            'title': 'Python Backend Developer',
            'company': 'Tech Solutions',
            'description': 'Develop REST APIs using Django.',
            'location': 'Pune',
            'salary': '5-8 LPA',
            'skills': 'Python, Django, MySQL',
            'job_type': 'full_time',
            'is_active': True
        }

        # Create sample job

        self.job = Job.objects.create(
            recruiter=self.recruiter,
            **self.job_data
        )


    # Test 1: Recruiter can create a job

    def test_recruiter_can_create_job(self):

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.post(
            '/api/jobs/create/',
            self.job_data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(Job.objects.count(), 2)

        created_job = Job.objects.get(
            id=response.data['id']
        )

        self.assertEqual(
            created_job.recruiter,
            self.recruiter
        )


    # Test 2: Student cannot create a job

    def test_student_cannot_create_job(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.post(
            '/api/jobs/create/',
            self.job_data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertEqual(Job.objects.count(), 1)


    # Test 3: Guest cannot create a job

    def test_guest_cannot_create_job(self):

        response = self.client.post(
            '/api/jobs/create/',
            self.job_data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


    # Test 4: Student can view active jobs

    def test_student_can_view_jobs(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            '/api/jobs/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]['title'],
            self.job.title
        )


    # Test 5: Inactive jobs are hidden

    def test_inactive_jobs_are_hidden(self):

        self.job.is_active = False
        self.job.save()

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            '/api/jobs/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 0)


    # Test 6: Recruiter can update own job

    def test_recruiter_can_update_own_job(self):

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.patch(
            f'/api/jobs/{self.job.id}/update/',
            {'salary': '8-10 LPA'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.salary,
            '8-10 LPA'
        )


    # Test 7: Other recruiter cannot update job

    def test_other_recruiter_cannot_update_job(self):

        self.client.force_authenticate(
            user=self.other_recruiter
        )

        response = self.client.patch(
            f'/api/jobs/{self.job.id}/update/',
            {'salary': '20 LPA'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.salary,
            '5-8 LPA'
        )


    # Test 8: Student cannot update job

    def test_student_cannot_update_job(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.patch(
            f'/api/jobs/{self.job.id}/update/',
            {'salary': '20 LPA'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )


    # Test 9: Recruiter can delete own job

    def test_recruiter_can_delete_own_job(self):

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.delete(
            f'/api/jobs/{self.job.id}/delete/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Job.objects.filter(
                id=self.job.id
            ).exists()
        )


    # Test 10: Other recruiter cannot delete job

    def test_other_recruiter_cannot_delete_job(self):

        self.client.force_authenticate(
            user=self.other_recruiter
        )

        response = self.client.delete(
            f'/api/jobs/{self.job.id}/delete/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertTrue(
            Job.objects.filter(
                id=self.job.id
            ).exists()
        )


    # Test 11: Recruiter can view only own jobs

    def test_recruiter_can_view_only_own_jobs(self):

        Job.objects.create(
            recruiter=self.other_recruiter,
            **self.job_data
        )

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.get(
            '/api/jobs/my-jobs/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]['id'],
            self.job.id
        )


    # Test 12: Job search

    def test_job_search(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            '/api/jobs/',
            {'search': 'Python'}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        response = self.client.get(
            '/api/jobs/',
            {'search': 'Java'}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 0)


    # Test 13: Job location filter

    def test_job_location_filter(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            '/api/jobs/',
            {'location': 'Pune'}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        response = self.client.get(
            '/api/jobs/',
            {'location': 'Mumbai'}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 0)


    # Test 14: Job type filter

    def test_job_type_filter(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            '/api/jobs/',
            {'job_type': 'full_time'}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        response = self.client.get(
            '/api/jobs/',
            {'job_type': 'internship'}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 0)