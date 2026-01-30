from django.test import TestCase, Client
from django.contrib.auth import get_user_model


class AdminDashboardTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.staff = User.objects.create_user("admin2", "a2@example.com", "pass")
        self.staff.is_staff = True
        self.staff.is_superuser = True
        self.staff.save()
        self.client = Client()

    def test_admin_dashboard_requires_staff(self):
        r = self.client.get("/admin/dashboard/")
        self.assertIn(r.status_code, (302, 401, 403))

    def test_admin_dashboard_for_staff(self):
        self.client.force_login(self.staff)
        r = self.client.get("/admin/dashboard/")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Site Admin Dashboard", r.content)
