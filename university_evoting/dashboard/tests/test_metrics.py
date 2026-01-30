from django.test import TestCase, Client
from django.contrib.auth import get_user_model


class MetricsTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.staff = User.objects.create_user("metrics_admin", "m@example.com", "pass")
        self.staff.is_staff = True
        self.staff.save()
        self.client = Client()

    def test_timeseries_and_csv(self):
        self.client.force_login(self.staff)
        r = self.client.get("/dashboard/metrics/timeseries/")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("dates", data)

        r2 = self.client.get("/dashboard/metrics/export.csv")
        self.assertEqual(r2.status_code, 200)
        self.assertIn(b"date", r2.content.lower())
