from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Profile
from jobs.models import Job
from .models import Application


class ApplicationTests(APITestCase):

    def setUp(self):

        cache.clear()
        self.addCleanup(cache.clear)

        # Create test users

        self.student = User.objects.create_user(
            username='teststudent',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.student,
            role='student'
        )

        self.other_student = User.objects.create_user(
            username='otherstudent',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.other_student,
            role='student'
        )

        self.recruiter = User.objects.create_user(
            username='testrecruiter',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.recruiter,
            role='recruiter'
        )

        self.other_recruiter = User.objects.create_user(
            username='otherrecruiter',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.other_recruiter,
            role='recruiter'
        )

        # Create sample job

        self.job = Job.objects.create(
            recruiter=self.recruiter,
            title='Python Backend Developer',
            company='Tech Solutions',
            description='Develop Django REST APIs.',
            location='Pune',
            salary='5-8 LPA',
            skills='Python, Django, MySQL',
            job_type='full_time',
            is_active=True
        )

        self.apply_url = '/api/applications/apply/'

        self.my_applications_url = (
            '/api/applications/my-applications/'
        )


    # Helper function

    def create_application(self, application_status='pending'):

        return Application.objects.create(
            student=self.student,
            job=self.job,
            status=application_status
        )


    # Test 1: Student can apply for a job

    def test_student_can_apply(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.post(
            self.apply_url,
            {'job': self.job.id},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        application = Application.objects.get(
            student=self.student,
            job=self.job
        )

        self.assertEqual(
            application.status,
            'pending'
        )


    # Test 2: Duplicate application prevention

    def test_duplicate_application(self):

        self.create_application()

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.post(
            self.apply_url,
            {'job': self.job.id},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(
            Application.objects.count(),
            1
        )


    # Test 3: Cannot apply for inactive job

    def test_cannot_apply_for_inactive_job(self):

        self.job.is_active = False
        self.job.save()

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.post(
            self.apply_url,
            {'job': self.job.id},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(
            Application.objects.count(),
            0
        )


    # Test 4: Recruiter cannot apply

    def test_recruiter_cannot_apply(self):

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.post(
            self.apply_url,
            {'job': self.job.id},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )


    # Test 5: Guest cannot apply

    def test_guest_cannot_apply(self):

        response = self.client.post(
            self.apply_url,
            {'job': self.job.id},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


    # Test 6: Student can view only own applications

    def test_student_views_own_applications(self):

        application = self.create_application()

        Application.objects.create(
            student=self.other_student,
            job=self.job
        )

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            self.my_applications_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]['id'],
            application.id
        )


    # Test 7: Recruiter can view applicants

    def test_recruiter_can_view_applicants(self):

        self.create_application()

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.get(
            f'/api/applications/job/{self.job.id}/applicants/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)


    # Test 8: Other recruiter cannot view applicants

    def test_other_recruiter_cannot_view_applicants(self):

        self.create_application()

        self.client.force_authenticate(
            user=self.other_recruiter
        )

        response = self.client.get(
            f'/api/applications/job/{self.job.id}/applicants/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )


    # Test 9: Recruiter can shortlist application

    def test_recruiter_can_shortlist(self):

        application = self.create_application()

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.patch(
            f'/api/applications/{application.id}/status/',
            {'status': 'shortlisted'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            'shortlisted'
        )


    # Test 10: Recruiter can select shortlisted student

    def test_recruiter_can_select(self):

        application = self.create_application(
            'shortlisted'
        )

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.patch(
            f'/api/applications/{application.id}/status/',
            {'status': 'selected'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            'selected'
        )


    # Test 11: Recruiter can reject application

    def test_recruiter_can_reject(self):

        application = self.create_application()

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.patch(
            f'/api/applications/{application.id}/status/',
            {'status': 'rejected'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            'rejected'
        )


    # Test 12: Invalid status transition

    def test_invalid_status_transition(self):

        application = self.create_application()

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.patch(
            f'/api/applications/{application.id}/status/',
            {'status': 'selected'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            'pending'
        )


    # Test 13: Student cannot change application status

    def test_student_cannot_change_status(self):

        application = self.create_application()

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.patch(
            f'/api/applications/{application.id}/status/',
            {'status': 'selected'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            'pending'
        )


    # Test 14: Other recruiter cannot change status

    def test_other_recruiter_cannot_change_status(self):

        application = self.create_application()

        self.client.force_authenticate(
            user=self.other_recruiter
        )

        response = self.client.patch(
            f'/api/applications/{application.id}/status/',
            {'status': 'shortlisted'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            'pending'
        )


    # Test 15: Cannot delete job with applications

    def test_cannot_delete_job_with_applications(self):

        application = self.create_application()

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.delete(
            f'/api/jobs/{self.job.id}/delete/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.assertTrue(
            Job.objects.filter(
                id=self.job.id
            ).exists()
        )

        self.assertTrue(
            Application.objects.filter(
                id=application.id
            ).exists()
        )


    # Test 16: Finalized application cannot be reopened

    def test_finalized_application_cannot_be_reopened(self):

        application = self.create_application(
            'selected'
        )

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.patch(
            f'/api/applications/{application.id}/status/',
            {'status': 'pending'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            'selected'
        )


    # Test 17: Student cannot manipulate application status

    def test_student_cannot_manipulate_application(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.post(
            self.apply_url,
            {
                'job': self.job.id,
                'student': self.other_student.id,
                'status': 'selected'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        application = Application.objects.get(
            job=self.job
        )

        self.assertEqual(
            application.student,
            self.student
        )

        self.assertEqual(
            application.status,
            'pending'
        )