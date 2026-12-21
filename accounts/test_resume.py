import tempfile

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings

from rest_framework import status
from rest_framework.test import APITransactionTestCase

from accounts.models import Profile
from jobs.models import Job
from applications.models import Application


class ResumeTests(APITransactionTestCase):

    def setUp(self):

        cache.clear()
        self.addCleanup(cache.clear)

        # Temporary media folder

        self.temp_media = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_media.cleanup)

        media_settings = override_settings(
            MEDIA_ROOT=self.temp_media.name
        )

        media_settings.enable()
        self.addCleanup(media_settings.disable)

        # Create student

        self.student = User.objects.create_user(
            username='resumestudent',
            email='resumestudent@example.com',
            password='SecurePass@2026!'
        )

        self.profile = Profile.objects.create(
            user=self.student,
            role='student'
        )

        # Create recruiter

        self.recruiter = User.objects.create_user(
            username='resumerecruiter',
            email='resumerecruiter@example.com',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.recruiter,
            role='recruiter'
        )

        # Create another recruiter

        self.other_recruiter = User.objects.create_user(
            username='otherrecruiter',
            email='otherrecruiter@example.com',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.other_recruiter,
            role='recruiter'
        )

        # Create sample job

        self.job = Job.objects.create(
            recruiter=self.recruiter,
            title='Python Developer',
            company='Tech Solutions',
            description='Develop REST APIs.',
            location='Pune',
            salary='5-8 LPA',
            skills='Python, Django',
            job_type='full_time',
            is_active=True
        )

        self.upload_url = '/api/resume/upload/'
        self.download_url = '/api/resume/download/'

        self.pdf_content = b'%PDF-1.4 Test resume content'


    # Helper function to create test PDF

    def create_pdf(self, filename='resume.pdf'):

        return SimpleUploadedFile(
            filename,
            self.pdf_content,
            content_type='application/pdf'
        )


    # Helper function to upload resume

    def upload_resume(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.post(
            self.upload_url,
            {'resume': self.create_pdf()},
            format='multipart'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.profile.refresh_from_db()

        return response


    # Test 1: Successful resume upload

    def test_successful_resume_upload(self):

        self.upload_resume()

        self.assertTrue(self.profile.resume)

        self.assertTrue(
            self.profile.resume.storage.exists(
                self.profile.resume.name
            )
        )


    # Test 2: Reject non-PDF file

    def test_reject_non_pdf_file(self):

        self.client.force_authenticate(
            user=self.student
        )

        file = SimpleUploadedFile(
            'resume.txt',
            b'This is a text file',
            content_type='text/plain'
        )

        response = self.client.post(
            self.upload_url,
            {'resume': file},
            format='multipart'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )


    # Test 3: Reject fake PDF

    def test_reject_fake_pdf(self):

        self.client.force_authenticate(
            user=self.student
        )

        file = SimpleUploadedFile(
            'fake.pdf',
            b'This is not a PDF file',
            content_type='application/pdf'
        )

        response = self.client.post(
            self.upload_url,
            {'resume': file},
            format='multipart'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )


    # Test 4: Reject large PDF

    def test_reject_large_pdf(self):

        self.client.force_authenticate(
            user=self.student
        )

        large_content = (
            b'%PDF-1.4' + b'a' * (5 * 1024 * 1024)
        )

        file = SimpleUploadedFile(
            'large.pdf',
            large_content,
            content_type='application/pdf'
        )

        response = self.client.post(
            self.upload_url,
            {'resume': file},
            format='multipart'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )


    # Test 5: Recruiter cannot upload resume

    def test_recruiter_cannot_upload_resume(self):

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.post(
            self.upload_url,
            {'resume': self.create_pdf()},
            format='multipart'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )


    # Test 6: Guest cannot upload resume

    def test_guest_cannot_upload_resume(self):

        response = self.client.post(
            self.upload_url,
            {'resume': self.create_pdf()},
            format='multipart'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


    # Test 7: Student can download own resume

    def test_student_can_download_resume(self):

        self.upload_resume()

        response = self.client.get(
            self.download_url
        )

        try:

            self.assertEqual(
                response.status_code,
                status.HTTP_200_OK
            )

            self.assertEqual(
                response['Content-Type'],
                'application/pdf'
            )

            content = b''.join(
                response.streaming_content
            )

            self.assertEqual(
                content,
                self.pdf_content
            )

        finally:

            response.close()


    # Test 8: Resume not found

    def test_resume_not_found(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.client.get(
            self.download_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )


    # Test 9: Guest cannot download resume

    def test_guest_cannot_download_resume(self):

        self.upload_resume()

        self.client.force_authenticate(user=None)

        response = self.client.get(
            self.download_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


    # Test 10: Recruiter can download applicant resume

    def test_recruiter_can_download_applicant_resume(self):

        self.upload_resume()

        application = Application.objects.create(
            student=self.student,
            job=self.job
        )

        self.client.force_authenticate(
            user=self.recruiter
        )

        response = self.client.get(
            f'/api/applications/{application.id}/resume/'
        )

        try:

            self.assertEqual(
                response.status_code,
                status.HTTP_200_OK
            )

            content = b''.join(
                response.streaming_content
            )

            self.assertEqual(
                content,
                self.pdf_content
            )

        finally:

            response.close()


    # Test 11: Other recruiter cannot download resume

    def test_other_recruiter_cannot_download_resume(self):

        self.upload_resume()

        application = Application.objects.create(
            student=self.student,
            job=self.job
        )

        self.client.force_authenticate(
            user=self.other_recruiter
        )

        response = self.client.get(
            f'/api/applications/{application.id}/resume/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )


    # Test 12: Student can replace old resume

    def test_student_can_replace_resume(self):

        self.upload_resume()

        old_resume = self.profile.resume.name

        storage = self.profile.resume.storage

        response = self.client.post(
            self.upload_url,
            {
                'resume': self.create_pdf(
                    'updated_resume.pdf'
                )
            },
            format='multipart'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.profile.refresh_from_db()

        self.assertNotEqual(
            self.profile.resume.name,
            old_resume
        )

        self.assertFalse(
            storage.exists(old_resume)
        )

        self.assertTrue(
            storage.exists(self.profile.resume.name)
        )