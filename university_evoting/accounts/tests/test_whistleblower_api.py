from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import WhistleblowerReport

class WhistleblowerAPITest(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username='wb', email='wb@example.com', password='password')
        # create profile with role whistleblower
        from accounts.models import Profile
        Profile.objects.create(user=self.user, role='whistleblower')
        self.client = Client()
        self.client.login(username='wb', password='password')

    def test_post_report_with_valid_and_invalid_files(self):
        url = '/api/accounts/whistleblower-reports/'
        small_txt = SimpleUploadedFile('a.txt', b'hello', content_type='text/plain')
        large = SimpleUploadedFile('big.mp4', b'a' * (11 * 1024 * 1024), content_type='video/mp4')
        bad_type = SimpleUploadedFile('malicious.exe', b'data', content_type='application/x-msdownload')
        resp = self.client.post(url, {
            'title': 'Test',
            'description': 'desc',
        }, files={'files': [small_txt, large, bad_type]})
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data.get('ok'))
        self.assertIn('attachments_saved', data)
        self.assertIn('attachments_skipped', data)
        # small file should be saved
        self.assertTrue(any(a['name']=='a.txt' for a in data['attachments_saved']), msg=f"attachments_saved={data.get('attachments_saved')} attachments_skipped={data.get('attachments_skipped')}")
        # large and bad_type should be skipped
        skipped_names = [s['name'] for s in data['attachments_skipped']]
        self.assertIn('big.mp4', skipped_names)
        self.assertIn('malicious.exe', skipped_names)

    def test_protected_view_requires_role(self):
        # Test view permission using the view callable to avoid template rendering issues
        from django.test.client import RequestFactory
        from accounts.template_views import WhistleblowerView
        factory = RequestFactory()
        view = WhistleblowerView.as_view()
        req = factory.get('/accounts/audit/whistleblower/')
        req.user = self.user
        resp = view(req)
        # should be a TemplateResponse-like with status_code 200
        self.assertEqual(getattr(resp, 'status_code', 200), 200)

        # create non-whistleblower user
        User = get_user_model()
        u2 = User.objects.create_user(username='u2', email='u2@example.com', password='pwd')
        from accounts.models import Profile
        Profile.objects.create(user=u2, role='student')
        req2 = factory.get('/accounts/audit/whistleblower/')
        req2.user = u2
        resp2 = view(req2)
        # access_denied returns a 403 response
        self.assertEqual(getattr(resp2, 'status_code', 403), 403)
