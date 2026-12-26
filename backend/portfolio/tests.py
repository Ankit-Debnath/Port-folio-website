import json
import os
import shutil
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.test import APIClient, APITestCase

from .admin import ProfileAdminForm, ProjectAdminForm
from .models import Experience, Profile, Project
from .validators import MAX_IMAGE_PIXELS, MAX_UPLOAD_SIZE_BYTES, validate_uploaded_image, validate_uploaded_pdf


class CsrfAndAuthenticationTests(APITestCase):
    def setUp(self):
        cache.clear()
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
        cache.clear()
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
        cache.clear()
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


class LoginRateLimitTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient(enforce_csrf_checks=True)
        self.admin = User.objects.create_user(
            username='throttle-admin',
            password='valid-test-password-123',
            is_staff=True,
            is_superuser=True,
        )

    def initialize_csrf(self):
        response = self.client.get('/api/csrf/')
        self.assertEqual(response.status_code, 200)
        return response.json()['csrfToken']

    def test_repeated_login_attempts_return_429_with_retry_after(self):
        token = self.initialize_csrf()
        for _ in range(5):
            response = self.client.post(
                '/api/auth/login/',
                {'username': self.admin.username, 'password': 'wrong-password'},
                format='json',
                HTTP_X_CSRFTOKEN=token,
            )
            self.assertEqual(response.status_code, 401)
            self.assertEqual(response.json(), {'detail': 'Invalid credentials.'})

        throttled = self.client.post(
            '/api/auth/login/',
            {'username': self.admin.username, 'password': 'valid-test-password-123'},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(throttled.status_code, 429)
        self.assertIn('Retry-After', throttled.headers)

        # Public GET endpoints remain unthrottled
        self.assertEqual(self.client.get('/api/profile/').status_code, 200)
        self.assertEqual(self.client.get('/api/projects/').status_code, 200)
        self.assertEqual(self.client.get('/api/experiences/').status_code, 200)


class FileUploadSecurityTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.media_dir = tempfile.mkdtemp()
        self.settings_override = override_settings(MEDIA_ROOT=self.media_dir)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.addCleanup(shutil.rmtree, self.media_dir, True)

        self.client = APIClient(enforce_csrf_checks=True)
        self.admin = User.objects.create_user(
            username='upload-admin',
            password='valid-test-password-123',
            is_staff=True,
            is_superuser=True,
        )
        self.regular_user = User.objects.create_user(
            username='upload-user',
            password='valid-test-password-123',
            is_staff=False,
            is_superuser=False,
        )
        self.profile = Profile.objects.create(
            name='Upload Test',
            title='Engineer',
            bio='Bio',
            email='upload@example.com',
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

    def make_png(self, name='valid.png'):
        buffer = BytesIO()
        Image.new('RGB', (4, 4), (40, 80, 120)).save(buffer, format='PNG')
        return SimpleUploadedFile(name, buffer.getvalue(), content_type='image/png')

    def make_pdf(self, name='resume.pdf'):
        payload = (
            b'%PDF-1.4\n'
            b'1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n'
            b'2 0 obj\n<< /Type /Pages /Kids [] /Count 0 >>\nendobj\n'
            b'%%EOF\n'
        )
        return SimpleUploadedFile(name, payload, content_type='application/pdf')

    def test_valid_image_and_pdf_uploads_succeed(self):
        self.login_as_admin()
        token = self.initialize_csrf()

        profile_resp = self.client.patch(
            '/api/admin/profile/',
            {'profile_image': self.make_png('avatar.png'), 'resume': self.make_pdf('cv.pdf')},
            format='multipart',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(profile_resp.status_code, 200)

        token = self.initialize_csrf()
        project_resp = self.client.post(
            '/api/admin/projects/',
            {
                'title': 'Secure Upload Project',
                'description': 'Valid image project',
                'image': self.make_png('project.png'),
            },
            format='multipart',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(project_resp.status_code, 201)
        self.assertEqual(Project.objects.count(), 1)

    def test_oversized_and_disguised_uploads_are_rejected(self):
        self.login_as_admin()
        oversized_bytes = b'A' * (MAX_UPLOAD_SIZE_BYTES + 10)

        invalid_images = [
            SimpleUploadedFile('big.png', oversized_bytes, content_type='image/png'),
            SimpleUploadedFile('evil.svg', b'<svg xmlns="http://www.w3.org/2000/svg"></svg>', content_type='image/svg+xml'),
            SimpleUploadedFile('disguised.png', b'<html><script>alert(1)</script></html>', content_type='image/png'),
            SimpleUploadedFile('exe.png', b'MZ\x90\x00binary', content_type='image/png'),
        ]
        for bad_file in invalid_images:
            token = self.initialize_csrf()
            resp = self.client.patch(
                '/api/admin/profile/',
                {'profile_image': bad_file},
                format='multipart',
                HTTP_X_CSRFTOKEN=token,
            )
            self.assertEqual(resp.status_code, 400, f'Expected 400 for {bad_file.name}')

        invalid_pdfs = [
            SimpleUploadedFile('big.pdf', b'%PDF-1.4\n' + oversized_bytes + b'\nobj\n%%EOF', content_type='application/pdf'),
            SimpleUploadedFile('fake.pdf', b'<html><body>Not a PDF</body></html>', content_type='application/pdf'),
            SimpleUploadedFile('svg.pdf', b'<svg onload="alert(1)"></svg>', content_type='application/pdf'),
            SimpleUploadedFile('exe.pdf', b'MZ\x90\x00fakeexe', content_type='application/pdf'),
            SimpleUploadedFile('broken.pdf', b'%PDF-1.4\ntruncated content only', content_type='application/pdf'),
            SimpleUploadedFile('wrong.html', b'<html>hi</html>', content_type='text/html'),
        ]
        for bad_pdf in invalid_pdfs:
            token = self.initialize_csrf()
            resp = self.client.patch(
                '/api/admin/profile/',
                {'resume': bad_pdf},
                format='multipart',
                HTTP_X_CSRFTOKEN=token,
            )
            self.assertEqual(resp.status_code, 400, f'Expected 400 for {bad_pdf.name}')

    def test_project_image_rejects_disguised_file(self):
        self.login_as_admin()
        token = self.initialize_csrf()
        resp = self.client.post(
            '/api/admin/projects/',
            {
                'title': 'Bad Image Project',
                'description': 'Should fail',
                'image': SimpleUploadedFile('bad.png', b'<svg></svg>', content_type='image/png'),
            },
            format='multipart',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn('image', resp.json())

    def test_upload_endpoints_enforce_admin_authorization(self):
        token = self.initialize_csrf()
        self.assertEqual(
            self.client.patch('/api/admin/profile/', {'resume': self.make_pdf()}, format='multipart', HTTP_X_CSRFTOKEN=token).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(
                '/api/admin/projects/',
                {'title': 'Blocked', 'description': 'Blocked', 'image': self.make_png()},
                format='multipart',
                HTTP_X_CSRFTOKEN=token,
            ).status_code,
            403,
        )

        self.client.force_login(self.regular_user)
        token = self.initialize_csrf()
        self.assertEqual(
            self.client.patch('/api/admin/profile/', {'profile_image': self.make_png()}, format='multipart', HTTP_X_CSRFTOKEN=token).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(
                '/api/admin/projects/',
                {'title': 'Blocked', 'description': 'Blocked', 'image': self.make_png()},
                format='multipart',
                HTTP_X_CSRFTOKEN=token,
            ).status_code,
            403,
        )

    def test_django_admin_forms_reject_invalid_uploads(self):
        bad_profile_form = ProfileAdminForm(
            data={'name': 'Test', 'title': 'Eng', 'bio': 'Bio', 'email': 'a@example.com'},
            files={
                'profile_image': SimpleUploadedFile('fake.png', b'<html>no</html>', content_type='image/png'),
                'resume': SimpleUploadedFile('bad.pdf', b'%PDF-1.4 incomplete', content_type='application/pdf'),
            },
            instance=self.profile,
        )
        self.assertFalse(bad_profile_form.is_valid())
        self.assertIn('profile_image', bad_profile_form.errors)
        self.assertIn('resume', bad_profile_form.errors)

        bad_project_form = ProjectAdminForm(
            data={'title': 'Proj', 'description': 'Desc', 'technologies': '[]', 'is_featured': False, 'is_published': True},
            files={'image': SimpleUploadedFile('evil.svg', b'<svg></svg>', content_type='image/svg+xml')},
        )
        self.assertFalse(bad_project_form.is_valid())
        self.assertIn('image', bad_project_form.errors)

    def test_validators_reject_path_traversal_filenames(self):
        class RawNamedFile(BytesIO):
            def __init__(self, data, name, content_type):
                super().__init__(data)
                self.name = name
                self.size = len(data)
                self.content_type = content_type

        png_data = self.make_png('traversal.png').read()
        raw_png = RawNamedFile(png_data, '../traversal.png', 'image/png')
        with self.assertRaises(ValidationError):
            validate_uploaded_image(raw_png)

        pdf_data = self.make_pdf('traversal.pdf').read()
        raw_pdf = RawNamedFile(pdf_data, '../../traversal.pdf', 'application/pdf')
        with self.assertRaises(ValidationError):
            validate_uploaded_pdf(raw_pdf)

    def test_oversized_pixel_dimensions_and_decompression_bombs_rejected(self):
        # Genuine 7000x6000 PNG (42,000,000 pixels > 40,000,000 limit, well under 5 MB compressed)
        buffer = BytesIO()
        Image.new('1', (7000, 6000), 0).save(buffer, format='PNG')
        high_pixel_png = SimpleUploadedFile('huge-dims.png', buffer.getvalue(), content_type='image/png')
        self.assertLess(high_pixel_png.size, MAX_UPLOAD_SIZE_BYTES)

        with self.assertRaises(ValidationError):
            validate_uploaded_image(high_pixel_png)
        self.assertEqual(high_pixel_png.tell(), 0)

        self.login_as_admin()
        token = self.initialize_csrf()
        profile_resp = self.client.patch(
            '/api/admin/profile/',
            {'profile_image': SimpleUploadedFile('huge-dims.png', buffer.getvalue(), content_type='image/png')},
            format='multipart',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(profile_resp.status_code, 400)
        self.assertIn('profile_image', profile_resp.json())

        token = self.initialize_csrf()
        project_resp = self.client.post(
            '/api/admin/projects/',
            {
                'title': 'Huge Dims Project',
                'description': 'Should reject oversized pixel count',
                'image': SimpleUploadedFile('huge-dims.png', buffer.getvalue(), content_type='image/png'),
            },
            format='multipart',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(project_resp.status_code, 400)
        self.assertIn('image', project_resp.json())

        # Pillow DecompressionBombWarning and DecompressionBombError handling
        warn_buf = BytesIO()
        Image.new('RGB', (12, 12), (10, 20, 30)).save(warn_buf, format='PNG')
        bomb_warn_file = SimpleUploadedFile('warn.png', warn_buf.getvalue(), content_type='image/png')

        err_buf = BytesIO()
        Image.new('RGB', (15, 15), (10, 20, 30)).save(err_buf, format='PNG')
        bomb_err_file = SimpleUploadedFile('bomb.png', err_buf.getvalue(), content_type='image/png')

        with patch.object(Image, 'MAX_IMAGE_PIXELS', 100):
            with self.assertRaises(ValidationError):
                validate_uploaded_image(bomb_warn_file)
            self.assertEqual(bomb_warn_file.tell(), 0)

            with self.assertRaises(ValidationError):
                validate_uploaded_image(bomb_err_file)
            self.assertEqual(bomb_err_file.tell(), 0)

        self.assertEqual(MAX_IMAGE_PIXELS, 40_000_000)


class SecurityHardeningTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient(enforce_csrf_checks=True)
        self.admin = User.objects.create_user(
            username='sec-admin',
            password='valid-test-password-123',
            is_staff=True,
            is_superuser=True,
        )
        Profile.objects.create(
            name='Security Portfolio',
            title='Engineer',
            bio='Bio',
            email='sec@example.com',
        )

    def initialize_csrf(self):
        response = self.client.get('/api/csrf/')
        self.assertEqual(response.status_code, 200)
        return response.json()['csrfToken'], response

    def test_security_headers_present_on_responses(self):
        response = self.client.get('/api/profile/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get('X-Content-Type-Options'), 'nosniff')
        self.assertEqual(response.headers.get('X-Frame-Options'), 'DENY')
        self.assertEqual(response.headers.get('Referrer-Policy'), 'strict-origin-when-cross-origin')

    def test_production_hsts_and_https_redirect_behavior(self):
        with override_settings(
            DEBUG=False,
            SECURE_SSL_REDIRECT=True,
            SECURE_HSTS_SECONDS=3600,
            SECURE_HSTS_INCLUDE_SUBDOMAINS=False,
            SECURE_HSTS_PRELOAD=False,
            SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO', 'https'),
        ):
            http_response = self.client.get('/api/profile/')
            self.assertEqual(http_response.status_code, 301)
            self.assertEqual(http_response.headers.get('Location'), 'https://testserver/api/profile/')

            https_response = self.client.get('/api/profile/', HTTP_X_FORWARDED_PROTO='https')
            self.assertEqual(https_response.status_code, 200)
            hsts = https_response.headers.get('Strict-Transport-Security')
            self.assertEqual(hsts, 'max-age=3600')
            self.assertNotIn('includeSubDomains', hsts)
            self.assertNotIn('preload', hsts)

    def test_local_development_allows_http_without_hsts(self):
        with override_settings(DEBUG=True, SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0):
            response = self.client.get('/api/profile/')
            self.assertEqual(response.status_code, 200)
            self.assertNotIn('Strict-Transport-Security', response.headers)

    def test_email_backend_selection_and_deploy_settings_in_production_mode(self):
        # Django's test runner swaps MAILERS['default'] to locmem during tests;
        # verify the settings module selects console for DEBUG=True and smtp for DEBUG=False.
        self.assertEqual(
            settings.DEFAULT_EMAIL_BACKEND,
            'django.core.mail.backends.console.EmailBackend',
        )

        backend_dir = Path(settings.BASE_DIR)

        def inspect_settings(debug_value):
            env = os.environ.copy()
            env.update({
                'DEBUG': debug_value,
                'SECRET_KEY': 'test-only-placeholder-key-not-for-production-use-0123456789',
                'ALLOWED_HOSTS': 'testserver',
                'CORS_ALLOWED_ORIGINS': 'https://example.vercel.app',
                'CSRF_TRUSTED_ORIGINS': 'https://example.vercel.app',
                'DATABASE_URL': '',
                'EMAIL_BACKEND': '',
            })
            env.pop('DJANGO_SECRET_KEY', None)
            probe = subprocess.run(
                [
                    sys.executable,
                    '-c',
                    (
                        'import os, django; os.environ["DJANGO_SETTINGS_MODULE"]="config.settings"; '
                        'django.setup(); from django.conf import settings; '
                        'print(settings.MAILERS["default"]["BACKEND"]); '
                        'print(getattr(settings, "SECURE_SSL_REDIRECT", False), '
                        'getattr(settings, "SECURE_HSTS_SECONDS", 0), '
                        'getattr(settings, "SECURE_HSTS_INCLUDE_SUBDOMAINS", False), '
                        'getattr(settings, "SECURE_HSTS_PRELOAD", False))'
                    ),
                ],
                cwd=backend_dir,
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            return probe.stdout.strip().splitlines()

        dev_lines = inspect_settings('True')
        self.assertEqual(dev_lines[0], 'django.core.mail.backends.console.EmailBackend')
        self.assertEqual(dev_lines[1], 'False 0 False False')

        prod_lines = inspect_settings('False')
        self.assertEqual(prod_lines[0], 'django.core.mail.backends.smtp.EmailBackend')
        self.assertEqual(prod_lines[1], 'True 3600 False False')

    def test_sensitive_api_responses_set_no_cache_headers(self):
        def assert_no_cache(response):
            self.assertEqual(response.headers.get('Cache-Control'), 'no-store, private')
            self.assertEqual(response.headers.get('Pragma'), 'no-cache')

        # Unauthenticated auth/csrf endpoints
        token, csrf_resp = self.initialize_csrf()
        assert_no_cache(csrf_resp)

        unauth_me = self.client.get('/api/auth/me/')
        self.assertEqual(unauth_me.status_code, 403)
        assert_no_cache(unauth_me)

        bad_login = self.client.post(
            '/api/auth/login/',
            {'username': self.admin.username, 'password': 'wrong-password'},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(bad_login.status_code, 401)
        assert_no_cache(bad_login)

        # Authenticated login and admin endpoints
        login_resp = self.client.post(
            '/api/auth/login/',
            {'username': self.admin.username, 'password': 'valid-test-password-123'},
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(login_resp.status_code, 200)
        assert_no_cache(login_resp)

        for endpoint in (
            '/api/auth/me/',
            '/api/admin/dashboard/',
            '/api/admin/profile/',
            '/api/admin/projects/',
            '/api/admin/experiences/',
            '/api/admin/skills/',
            '/api/admin/education/',
            '/api/admin/messages/',
        ):
            resp = self.client.get(endpoint)
            self.assertEqual(resp.status_code, 200, f'Unexpected status on {endpoint}')
            assert_no_cache(resp)

        fresh_token, _ = self.initialize_csrf()
        logout_resp = self.client.post('/api/auth/logout/', {}, format='json', HTTP_X_CSRFTOKEN=fresh_token)
        self.assertEqual(logout_resp.status_code, 200)
        assert_no_cache(logout_resp)

    def test_public_portfolio_endpoints_preserve_expected_caching(self):
        for endpoint in (
            '/api/profile/',
            '/api/projects/',
            '/api/skills/',
            '/api/education/',
            '/api/experiences/',
            '/api/achievements/',
        ):
            resp = self.client.get(endpoint)
            self.assertEqual(resp.status_code, 200, f'Unexpected status on {endpoint}')
            self.assertNotIn('no-store', resp.headers.get('Cache-Control', ''))

    def test_vercel_security_headers_configuration(self):
        vercel_path = Path(settings.BASE_DIR).parent / 'frontend' / 'vercel.json'
        config = json.loads(vercel_path.read_text(encoding='utf-8'))

        self.assertEqual(
            config.get('rewrites'),
            [{'source': '/(.*)', 'destination': '/index.html'}],
        )
        header_rules = {rule['source']: {h['key']: h['value'] for h in rule['headers']} for rule in config['headers']}
        self.assertIn('/(.*)', header_rules)
        headers = header_rules['/(.*)']

        self.assertEqual(headers['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(headers['X-Frame-Options'], 'DENY')
        self.assertEqual(headers['Referrer-Policy'], 'strict-origin-when-cross-origin')
        self.assertEqual(
            headers['Permissions-Policy'],
            'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
        )

        csp = headers['Content-Security-Policy']
        self.assertIn("default-src 'self'", csp)
        self.assertIn("script-src 'self'", csp)
        self.assertNotIn("'unsafe-eval'", csp)
        self.assertIn("object-src 'none'", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertIn("connect-src 'self' https://port-folio-website-8acf.onrender.com", csp)
        self.assertNotIn('https://*.onrender.com', csp)
