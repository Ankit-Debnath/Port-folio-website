from django.contrib.auth.models import User
from rest_framework.test import APIClient, APITestCase


class CsrfAndAuthenticationTests(APITestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.admin = User.objects.create_user(
            username='csrf-test-admin',
            password='valid-test-password-123',
            is_staff=True,
            is_superuser=True,
        )

    def initialize_csrf(self):
        response = self.client.get('/api/csrf/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('csrftoken', self.client.cookies)
        token = response.json()['csrfToken']
        self.assertTrue(token)
        return token

    def test_csrf_endpoint_returns_valid_masked_token_and_cookie(self):
        token = self.initialize_csrf()
        self.assertEqual(len(token), 64)

    def test_login_requires_valid_csrf_token_and_retains_session(self):
        token = self.initialize_csrf()
        response = self.client.post(
            '/api/auth/login/',
            {'username': self.admin.username, 'password': 'valid-test-password-123'},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)

        me_response = self.client.get('/api/auth/me/')
        self.assertEqual(me_response.status_code, 200)
        self.assertEqual(me_response.json()['username'], self.admin.username)

    def test_login_rejects_invalid_csrf_token(self):
        self.initialize_csrf()
        response = self.client.post(
            '/api/auth/login/',
            {'username': self.admin.username, 'password': 'valid-test-password-123'},
            format='json',
            HTTP_X_CSRFTOKEN='invalid-token',
        )
        self.assertEqual(response.status_code, 403)

    def test_logout_requires_csrf_and_removes_authentication(self):
        token = self.initialize_csrf()
        login_response = self.client.post(
            '/api/auth/login/',
            {'username': self.admin.username, 'password': 'valid-test-password-123'},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(login_response.status_code, 200)

        token = self.initialize_csrf()
        logout_response = self.client.post(
            '/api/auth/logout/',
            {},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(logout_response.status_code, 200)
        self.assertEqual(self.client.get('/api/auth/me/').status_code, 403)

    def test_admin_crud_rejects_missing_csrf_and_accepts_valid_token(self):
        protected_response = self.client.post(
            '/api/admin/skills/',
            {'name': 'Python', 'category': 'Programming Languages', 'display_order': 1},
            format='json',
        )
        self.assertEqual(protected_response.status_code, 403)

        token = self.initialize_csrf()
        login_response = self.client.post(
            '/api/auth/login/',
            {'username': self.admin.username, 'password': 'valid-test-password-123'},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(login_response.status_code, 200)

        token = self.initialize_csrf()
        create_response = self.client.post(
            '/api/admin/skills/',
            {'name': 'Python', 'category': 'Programming Languages', 'display_order': 1},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(create_response.status_code, 201)

    def test_public_api_remains_available_without_csrf(self):
        response = self.client.get('/api/profile/')
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/projects/')
        self.assertEqual(response.status_code, 200)

        contact_response = self.client.post(
            '/api/contact/',
            {
                'name': 'Public Visitor',
                'email': 'visitor@example.com',
                'subject': 'Portfolio enquiry',
                'message': 'This is a valid contact message.',
            },
            format='json',
        )
        self.assertEqual(contact_response.status_code, 201)
