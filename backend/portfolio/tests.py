import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.test import APIClient, APITestCase

from .models import Experience, Profile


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


class ExperienceAPITests(APITestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.admin = User.objects.create_user(
            username='exp-test-admin',
            password='valid-test-password-123',
            is_staff=True,
            is_superuser=True,
        )
        self.regular_user = User.objects.create_user(
            username='exp-regular-user',
            password='valid-test-password-123',
            is_staff=False,
            is_superuser=False,
        )

    def initialize_csrf(self):
        response = self.client.get('/api/csrf/')
        self.assertEqual(response.status_code, 200)
        return response.json()['csrfToken']

    def login_as(self, username, password='valid-test-password-123'):
        token = self.initialize_csrf()
        response = self.client.post(
            '/api/auth/login/',
            {'username': username, 'password': password},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        return response

    def valid_payload(self, **overrides):
        payload = {
            'job_title': 'ML Engineering Intern',
            'company': 'Acme AI Labs',
            'employment_type': 'Internship',
            'location': 'Remote',
            'start_date': '2026-01-10',
            'end_date': '2026-06-10',
            'is_current': False,
            'description': 'Built RAG pipelines and evaluation benchmarks.',
            'display_order': 1,
        }
        payload.update(overrides)
        return payload

    def test_public_experiences_list_ordering_and_fields(self):
        Experience.objects.create(
            job_title='Older Primary',
            company='First Co',
            employment_type='Internship',
            location='Kolkata',
            start_date='2024-01-01',
            end_date='2024-06-01',
            is_current=False,
            description='First role',
            display_order=0,
        )
        Experience.objects.create(
            job_title='Newer Primary',
            company='Second Co',
            employment_type='Full-time',
            location='Remote',
            start_date='2025-05-01',
            end_date=None,
            is_current=True,
            description='Current role',
            display_order=0,
        )
        Experience.objects.create(
            job_title='Later Order',
            company='Third Co',
            employment_type='Freelance',
            location='',
            start_date='2026-01-01',
            end_date=None,
            is_current=True,
            description='Later display order',
            display_order=2,
        )

        response = self.client.get('/api/experiences/')
        self.assertEqual(response.status_code, 200)
        titles = [item['job_title'] for item in response.json()]
        self.assertEqual(titles, ['Newer Primary', 'Older Primary', 'Later Order'])
        self.assertNotIn('created_at', response.json()[0])
        self.assertNotIn('updated_at', response.json()[0])

        # Backward-compatible singular endpoint remains available
        singular_response = self.client.get('/api/experience/')
        self.assertEqual(singular_response.status_code, 200)
        self.assertEqual([item['job_title'] for item in singular_response.json()], titles)

    def test_unauthenticated_and_non_admin_requests_are_rejected(self):
        exp = Experience.objects.create(**self.valid_payload())
        token = self.initialize_csrf()

        self.assertEqual(self.client.get('/api/admin/experiences/').status_code, 403)
        self.assertEqual(
            self.client.post('/api/admin/experiences/', self.valid_payload(), format='json', HTTP_X_CSRFTOKEN=token).status_code,
            403,
        )
        self.assertEqual(
            self.client.patch(f'/api/admin/experiences/{exp.id}/', {'location': 'Delhi'}, format='json', HTTP_X_CSRFTOKEN=token).status_code,
            403,
        )
        self.assertEqual(
            self.client.delete(f'/api/admin/experiences/{exp.id}/', HTTP_X_CSRFTOKEN=token).status_code,
            403,
        )

        # Non-staff user cannot log in through admin login endpoint
        non_admin_login = self.login_as(self.regular_user.username)
        self.assertEqual(non_admin_login.status_code, 401)

        # Even if authenticated directly via force_login, non-staff user is denied
        self.client.force_login(self.regular_user)
        token = self.initialize_csrf()
        self.assertEqual(self.client.get('/api/admin/experiences/').status_code, 403)
        self.assertEqual(
            self.client.post('/api/admin/experiences/', self.valid_payload(), format='json', HTTP_X_CSRFTOKEN=token).status_code,
            403,
        )

    def test_admin_create_update_delete_experience_with_csrf(self):
        self.assertEqual(self.login_as(self.admin.username).status_code, 200)

        # Missing CSRF rejected
        self.assertEqual(
            self.client.post('/api/admin/experiences/', self.valid_payload(), format='json').status_code,
            403,
        )

        # Create
        token = self.initialize_csrf()
        create_response = self.client.post(
            '/api/admin/experiences/',
            self.valid_payload(),
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(create_response.status_code, 201)
        exp_id = create_response.json()['id']
        self.assertEqual(create_response.json()['company'], 'Acme AI Labs')
        self.assertIn('created_at', create_response.json())

        # Update to current role with end_date=null
        token = self.initialize_csrf()
        update_response = self.client.patch(
            f'/api/admin/experiences/{exp_id}/',
            {
                'job_title': 'Applied AI Engineer',
                'is_current': True,
                'end_date': None,
                'display_order': 0,
            },
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(update_response.json()['job_title'], 'Applied AI Engineer')
        self.assertTrue(update_response.json()['is_current'])
        self.assertIsNone(update_response.json()['end_date'])

        # Verify persisted via public endpoint
        public_list = self.client.get('/api/experiences/').json()
        self.assertEqual(len(public_list), 1)
        self.assertEqual(public_list[0]['job_title'], 'Applied AI Engineer')

        # Delete
        token = self.initialize_csrf()
        delete_response = self.client.delete(
            f'/api/admin/experiences/{exp_id}/',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(delete_response.status_code, 204)
        self.assertEqual(Experience.objects.count(), 0)

    def test_invalid_date_ranges_and_current_employment_validation(self):
        self.assertEqual(self.login_as(self.admin.username).status_code, 200)

        # End date before start date
        token = self.initialize_csrf()
        bad_range = self.client.post(
            '/api/admin/experiences/',
            self.valid_payload(start_date='2026-06-01', end_date='2026-01-01'),
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(bad_range.status_code, 400)
        self.assertIn('end_date', bad_range.json())

        # is_current=True with non-empty end_date
        token = self.initialize_csrf()
        bad_current = self.client.post(
            '/api/admin/experiences/',
            self.valid_payload(is_current=True, end_date='2026-06-01'),
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(bad_current.status_code, 400)
        self.assertIn('end_date', bad_current.json())

        # is_current=True with empty end_date succeeds
        token = self.initialize_csrf()
        good_current = self.client.post(
            '/api/admin/experiences/',
            self.valid_payload(is_current=True, end_date=None),
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(good_current.status_code, 201)
        exp_id = good_current.json()['id']

        # PATCH adding end_date while still is_current=True fails
        token = self.initialize_csrf()
        bad_patch = self.client.patch(
            f'/api/admin/experiences/{exp_id}/',
            {'end_date': '2026-09-01'},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(bad_patch.status_code, 400)
        self.assertIn('end_date', bad_patch.json())

        # PATCH blank description fails
        token = self.initialize_csrf()
        blank_desc = self.client.patch(
            f'/api/admin/experiences/{exp_id}/',
            {'description': '   '},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(blank_desc.status_code, 400)
        self.assertIn('description', blank_desc.json())

    def test_model_clean_validation(self):
        invalid_current = Experience(
            job_title='Engineer',
            company='Test Corp',
            start_date='2026-01-01',
            end_date='2026-05-01',
            is_current=True,
            description='Work',
        )
        with self.assertRaises(ValidationError):
            invalid_current.full_clean()

        invalid_range = Experience(
            job_title='Engineer',
            company='Test Corp',
            start_date='2026-06-01',
            end_date='2026-01-01',
            is_current=False,
            description='Work',
        )
        with self.assertRaises(ValidationError):
            invalid_range.full_clean()

        valid_current = Experience(
            job_title='Engineer',
            company='Test Corp',
            start_date='2026-01-01',
            end_date=None,
            is_current=True,
            description='Work',
        )
        valid_current.full_clean()
