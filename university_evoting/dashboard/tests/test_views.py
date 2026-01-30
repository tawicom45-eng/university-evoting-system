from django.test import TestCase, Client
from django.contrib.auth import get_user_model


class DashboardViewTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.staff = User.objects.create_user("admin", "admin@example.com", "pass")
        self.staff.is_staff = True
        self.staff.is_superuser = True
        self.staff.save()
        self.client = Client()

    def test_index_requires_staff(self):
        # anonymous should be redirected to login
        r = self.client.get("/dashboard/")
        self.assertIn(r.status_code, (302, 401, 403))

    def test_metrics_api_for_staff(self):
        self.client.force_login(self.staff)
        r = self.client.get("/dashboard/metrics/")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("user_count", data)
