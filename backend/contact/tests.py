from django.core.cache import cache
from rest_framework.test import APIClient, APITestCase


class ContactRateLimitTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient(enforce_csrf_checks=True)

    def valid_payload(self, index=1):
        return {
            'name': f'Visitor {index}',
            'email': f'visitor{index}@example.com',
            'subject': 'Portfolio inquiry',
            'message': 'Hello, I would like to discuss a project opportunity.',
        }

    def test_contact_endpoint_rate_limits_and_returns_429(self):
        for i in range(5):
            response = self.client.post('/api/contact/', self.valid_payload(i), format='json')
            self.assertEqual(response.status_code, 201)

        throttled = self.client.post('/api/contact/', self.valid_payload(99), format='json')
        self.assertEqual(throttled.status_code, 429)
        self.assertIn('Retry-After', throttled.headers)

        # Public GET endpoints remain unthrottled
        self.assertEqual(self.client.get('/api/profile/').status_code, 200)
        self.assertEqual(self.client.get('/api/projects/').status_code, 200)

    def test_contact_validation_errors_still_return_400(self):
        response = self.client.post(
            '/api/contact/',
            {'name': 'Visitor', 'email': 'not-an-email', 'subject': 'Hi', 'message': 'short'},
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('email', response.json())
        self.assertIn('message', response.json())
