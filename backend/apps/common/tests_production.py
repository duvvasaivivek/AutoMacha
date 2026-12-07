"""Regression checks for production service and authorization boundaries."""
import io
import tempfile
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from asgiref.sync import async_to_sync
from apps.chat.middleware import get_user_from_token
from apps.accounts.authentication import MultiFieldModelBackend
from apps.accounts.serializers import UserRegistrationSerializer


class ProductionBoundaryTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            username='production_user', password='Password123!',
            institute_email='production@iiitk.ac.in', roll_number='124CS0999',
        )

    def test_readiness_rejects_cache_failure_without_leaking_details(self):
        with patch('django.core.cache.cache.set', side_effect=RuntimeError('redis://secret:password@host')):
            response = self.client.get('/health/ready/')
        self.assertEqual(response.status_code, 503)
        self.assertNotIn('password', str(response.data))

    def test_readiness_requires_cache_readback(self):
        with patch('django.core.cache.cache.get', return_value=None):
            self.assertEqual(self.client.get('/health/ready/').status_code, 503)

    def test_profile_edit_preserves_avatar_and_invalid_replacement(self):
        with tempfile.TemporaryDirectory() as directory, override_settings(MEDIA_ROOT=directory):
            image = io.BytesIO()
            Image.new('RGB', (10, 10)).save(image, format='PNG')
            self.user.profile_picture.save('existing.png', SimpleUploadedFile('existing.png', image.getvalue()))
            original = self.user.profile_picture.name
            storage = self.user.profile_picture.storage
            self.client.force_authenticate(self.user)
            response = self.client.patch('/api/profile/', {'first_name': 'Updated'}, format='json')
            self.assertEqual(response.status_code, 200)
            invalid = SimpleUploadedFile('invalid.png', b'not an image', content_type='image/png')
            self.assertEqual(self.client.patch('/api/profile/', {'profile_picture': invalid}, format='multipart').status_code, 400)
            self.user.refresh_from_db()
            self.assertEqual(self.user.profile_picture.name, original)
            self.assertTrue(storage.exists(original))

    def test_logout_cannot_blacklist_another_users_refresh_token(self):
        other = get_user_model().objects.create_user(
            username='other_owner', institute_email='other_owner@iiitk.ac.in', roll_number='124CS0998',
        )
        token = RefreshToken.for_user(other)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.post('/api/accounts/logout/', {'refresh': str(token)}).status_code, 400)
        RefreshToken(str(token))

    def test_inactive_user_cannot_authenticate_websocket(self):
        token = str(RefreshToken.for_user(self.user).access_token)
        self.user.is_active = False
        self.user.save(update_fields=['is_active'])
        self.assertFalse(async_to_sync(get_user_from_token)(token).is_authenticated)

    @override_settings(REQUIRE_VERIFIED_ACCOUNTS=True)
    def test_pending_account_cannot_login_in_production(self):
        self.user.verification_status = 'pending'
        self.user.save(update_fields=['verification_status'])
        backend = MultiFieldModelBackend()
        self.assertIsNone(backend.authenticate(None, username=self.user.username, password='Password123!'))
        self.user.verification_status = 'verified'
        self.user.save(update_fields=['verification_status'])
        self.assertIsNotNone(backend.authenticate(None, username=self.user.username, password='Password123!'))

    def test_registration_rejects_weak_password(self):
        serializer = UserRegistrationSerializer(data={
            'username': 'weak_password_user', 'password': '12345678',
            'institute_email': 'weak@iiitk.ac.in', 'roll_number': '124CS0997',
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)

    def test_api_responses_are_not_cacheable(self):
        response = self.client.get('/api/health/live/')
        self.assertEqual(response['Cache-Control'], 'no-store, private')
