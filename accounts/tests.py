from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Profile


# ==========================================
# ACCOUNT REGISTRATION AND LOGIN TESTS
# ==========================================

class AccountTests(APITestCase):

    def setUp(self):

        cache.clear()

        self.addCleanup(cache.clear)

        self.register_url = '/api/register/'

        self.login_url = '/api/login/'

        self.profile_url = '/api/profile/'

        self.user_data = {
            'username': 'teststudent',
            'email': 'teststudent@example.com',
            'password': 'SecurePass@2026!',
            'role': 'student'
        }


    # Test 1: Successful registration

    def test_successful_registration(self):

        response = self.client.post(
            self.register_url,
            self.user_data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        user = User.objects.get(
            username='teststudent'
        )

        self.assertTrue(
            user.check_password(
                self.user_data['password']
            )
        )

        self.assertEqual(
            user.profile.role,
            'student'
        )


    # Test 2: Duplicate username

    def test_duplicate_username(self):

        self.client.post(
            self.register_url,
            self.user_data,
            format='json'
        )

        duplicate_data = self.user_data.copy()

        duplicate_data['email'] = 'another@example.com'

        response = self.client.post(
            self.register_url,
            duplicate_data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn('username', response.data)


    # Test 3: Duplicate email

    def test_duplicate_email(self):

        self.client.post(
            self.register_url,
            self.user_data,
            format='json'
        )

        duplicate_data = self.user_data.copy()

        duplicate_data['username'] = 'anotherstudent'

        response = self.client.post(
            self.register_url,
            duplicate_data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn('email', response.data)


    # Test 4: Weak password

    def test_weak_password(self):

        weak_data = self.user_data.copy()

        weak_data['password'] = '12345'

        response = self.client.post(
            self.register_url,
            weak_data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn('password', response.data)

        self.assertFalse(
            User.objects.filter(
                username='teststudent'
            ).exists()
        )


    # Test 5: Invalid role

    def test_invalid_role(self):

        invalid_data = self.user_data.copy()

        invalid_data['role'] = 'admin'

        response = self.client.post(
            self.register_url,
            invalid_data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn('role', response.data)


    # Helper function to create a test user

    def create_test_user(self):

        user = User.objects.create_user(
            username=self.user_data['username'],
            email=self.user_data['email'],
            password=self.user_data['password']
        )

        Profile.objects.create(
            user=user,
            role='student'
        )

        return user


    # Test 6: Successful login

    def test_successful_login(self):

        self.create_test_user()

        response = self.client.post(
            self.login_url,
            {
                'username': self.user_data['username'],
                'password': self.user_data['password']
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn('access', response.data)

        self.assertIn('refresh', response.data)


    # Test 7: Incorrect password

    def test_invalid_login(self):

        self.create_test_user()

        response = self.client.post(
            self.login_url,
            {
                'username': self.user_data['username'],
                'password': 'WrongPassword123!'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertNotIn('access', response.data)


    # Test 8: Unauthorized profile access

    def test_unauthorized_profile(self):

        response = self.client.get(
            self.profile_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


    # Test 9: Authorized profile access

    def test_authorized_profile(self):

        self.create_test_user()

        login_response = self.client.post(
            self.login_url,
            {
                'username': self.user_data['username'],
                'password': self.user_data['password']
            },
            format='json'
        )

        self.assertEqual(
            login_response.status_code,
            status.HTTP_200_OK
        )

        access_token = login_response.data['access']

        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )

        response = self.client.get(
            self.profile_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data['username'],
            'teststudent'
        )

        self.assertEqual(
            response.data['role'],
            'student'
        )


# ==========================================
# JWT SECURITY TESTS
# ==========================================

class JWTSecurityTests(APITestCase):

    def setUp(self):

        cache.clear()

        self.addCleanup(cache.clear)

        self.user = User.objects.create_user(
            username='jwtstudent',
            email='jwtstudent@example.com',
            password='SecurePass@2026!'
        )

        Profile.objects.create(
            user=self.user,
            role='student'
        )

        self.login_url = '/api/login/'

        self.refresh_url = '/api/token/refresh/'

        self.logout_url = '/api/logout/'


    # Helper function to obtain JWT tokens

    def get_tokens(self):

        response = self.client.post(
            self.login_url,
            {
                'username': 'jwtstudent',
                'password': 'SecurePass@2026!'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        return response.data


    # Test 10: Successful token refresh

    def test_successful_token_refresh(self):

        tokens = self.get_tokens()

        response = self.client.post(
            self.refresh_url,
            {'refresh': tokens['refresh']},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn('access', response.data)


    # Test 11: Refresh token rotation

    def test_refresh_token_rotation(self):

        tokens = self.get_tokens()

        old_refresh = tokens['refresh']

        response = self.client.post(
            self.refresh_url,
            {'refresh': old_refresh},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn('refresh', response.data)

        self.assertNotEqual(
            old_refresh,
            response.data['refresh']
        )


    # Test 12: Old refresh token cannot be reused

    def test_old_refresh_token_blacklisted(self):

        tokens = self.get_tokens()

        old_refresh = tokens['refresh']

        first_response = self.client.post(
            self.refresh_url,
            {'refresh': old_refresh},
            format='json'
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK
        )

        second_response = self.client.post(
            self.refresh_url,
            {'refresh': old_refresh},
            format='json'
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


    # Test 13: Successful logout

    def test_successful_logout(self):

        tokens = self.get_tokens()

        response = self.client.post(
            self.logout_url,
            {'refresh': tokens['refresh']},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


    # Test 14: Refresh token rejected after logout

    def test_refresh_token_rejected_after_logout(self):

        tokens = self.get_tokens()

        refresh_token = tokens['refresh']

        logout_response = self.client.post(
            self.logout_url,
            {'refresh': refresh_token},
            format='json'
        )

        self.assertEqual(
            logout_response.status_code,
            status.HTTP_200_OK
        )

        response = self.client.post(
            self.refresh_url,
            {'refresh': refresh_token},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


    # Test 15: Invalid refresh token

    def test_invalid_refresh_token(self):

        response = self.client.post(
            self.refresh_url,
            {'refresh': 'invalid_test_token'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


    # Test 16: Login rate limiting

    def test_login_rate_limiting(self):

        for attempt in range(10):

            response = self.client.post(
                self.login_url,
                {
                    'username': 'nonexistentuser',
                    'password': 'WrongPassword123!'
                },
                format='json'
            )

            self.assertEqual(
                response.status_code,
                status.HTTP_400_BAD_REQUEST
            )

        response = self.client.post(
            self.login_url,
            {
                'username': 'nonexistentuser',
                'password': 'WrongPassword123!'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_429_TOO_MANY_REQUESTS
        )