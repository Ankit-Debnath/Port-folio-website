import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.test import APIClient, APITestCase

from .models import Profile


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


class ProfileImageTests(APITestCase):
    def setUp(self):
        self.media_dir = tempfile.mkdtemp()
        self.settings_override = override_settings(MEDIA_ROOT=self.media_dir)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.addCleanup(shutil.rmtree, self.media_dir, True)

        self.client = APIClient(enforce_csrf_checks=True)
        self.admin = User.objects.create_user(
            username='profile-test-admin',
            password='valid-test-password-123',
            is_staff=True,
            is_superuser=True,
        )
        self.profile = Profile.objects.create(
            name='Test Portfolio',
            title='Test Engineer',
            bio='Test bio',
            email='test@example.com',
        )

    def initialize_csrf(self):
        response = self.client.get('/api/csrf/')
        self.assertEqual(response.status_code, 200)
        return response.json()['csrfToken']

    def login_as_admin(self):
        token = self.initialize_csrf()
        response = self.client.post(
            '/api/auth/login/',
            {'username': self.admin.username, 'password': 'valid-test-password-123'},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)

    def uploaded_image(self):
        buffer = BytesIO()
        Image.new('RGBA', (1, 1), (255, 255, 255, 255)).save(buffer, format='PNG')
        return SimpleUploadedFile(
            'profile-test.png',
            buffer.getvalue(),
            content_type='image/png',
        )

    def test_upload_profile_image_and_save_profile_changes(self):
        self.login_as_admin()
        token = self.initialize_csrf()
        response = self.client.patch(
            '/api/admin/profile/',
            {
                'name': 'Updated Portfolio',
                'profile_image': self.uploaded_image(),
            },
            format='multipart',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)

        self.profile.refresh_from_db()
        self.assertEqual(self.profile.name, 'Updated Portfolio')
        self.assertTrue(self.profile.profile_image)
        self.assertTrue(self.profile.profile_image.name.startswith('profile/profile-test'))

    def test_unrelated_profile_update_preserves_existing_image(self):
        self.profile.profile_image = 'profile/existing.png'
        self.profile.save(update_fields=['profile_image'])

        self.login_as_admin()
        token = self.initialize_csrf()
        response = self.client.patch(
            '/api/admin/profile/',
            {'title': 'Updated Title'},
            format='multipart',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.profile_image.name, 'profile/existing.png')

    def test_empty_profile_image_field_preserves_existing_image(self):
        self.profile.profile_image = 'profile/existing.png'
        self.profile.save(update_fields=['profile_image'])

        self.login_as_admin()
        token = self.initialize_csrf()
        response = self.client.patch(
            '/api/admin/profile/',
            {'profile_image': ''},
            format='multipart',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.profile_image.name, 'profile/existing.png')

    def test_public_profile_api_returns_absolute_profile_image_url(self):
        self.profile.profile_image = 'profile/existing.png'
        self.profile.save(update_fields=['profile_image'])

        response = self.client.get('/api/profile/')
        self.assertEqual(response.status_code, 200)
        image_url = response.json()['profile_image']
        self.assertTrue(image_url.startswith('http://testserver/media/profile/'))
