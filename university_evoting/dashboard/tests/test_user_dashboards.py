from django.test import TestCase, Client
from django.contrib.auth import get_user_model


class UserDashboardAccessTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user("u1", "u1@example.com", "pass")
        self.staff = User.objects.create_user("adminu", "ad@example.com", "pass")
        self.staff.is_staff = True
        self.staff.save()
        self.client = Client()

    def test_owner_can_view(self):
        self.client.force_login(self.user)
        r = self.client.get(f"/dashboard/users/{self.user.username}/")
        self.assertEqual(r.status_code, 200)

    def test_other_non_staff_cannot_view(self):
        other = get_user_model().objects.create_user("other", "o@example.com", "pass")
        self.client.force_login(other)
        r = self.client.get(f"/dashboard/users/{self.user.username}/")
        self.assertEqual(r.status_code, 403)

    def test_staff_can_view_any(self):
        self.client.force_login(self.staff)
        r = self.client.get(f"/dashboard/users/{self.user.username}/")
        self.assertEqual(r.status_code, 200)
