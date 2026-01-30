from django.test import TestCase, RequestFactory, override_settings
from evoting_system import pages


class PasswordCodeTests(TestCase):
    def setUp(self):
        self.rf = RequestFactory()

    @override_settings(DEBUG=True, DEV_ALLOW_DEBUG_CODES=True, PASSWORD_RESET_MIN_INTERVAL=2)
    def test_send_code_rate_limit(self):
        req = self.rf.post('/api/password/send-code/', content_type='application/json', data=b'{"identifier":"noone@example.com"}')
        resp = pages.send_password_code(req)
        self.assertEqual(getattr(resp, 'status_code', 200), 200)

        # second immediate request should be rate-limited
        req2 = self.rf.post('/api/password/send-code/', content_type='application/json', data=b'{"identifier":"noone@example.com"}')
        resp2 = pages.send_password_code(req2)
        self.assertIn(getattr(resp2, 'status_code', 200), (429,))
