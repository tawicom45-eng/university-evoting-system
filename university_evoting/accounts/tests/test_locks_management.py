from django.test import TestCase, RequestFactory, override_settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.utils import timezone
from datetime import timedelta

from accounts.models import AccountLock
from accounts.admin import AccountLockAdmin


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend', ADMINS=(('Admin','admin@example.com'),))
class LockManagementTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser(username='admin', email='admin@example.com', password='pass')
        self.user = User.objects.create_user(username='jdoe', email='jdoe@example.com', password='pass')
        self.factory = RequestFactory()

    def test_relock_admin_action_notifies_user(self):
        # create a lock that is currently inactive
        al = AccountLock.objects.create(identifier=self.user.email, active=False, attempts=0)
        admin_instance = AccountLockAdmin(AccountLock, None)
        request = self.factory.post('/admin/accounts/accountlock/')
        request.user = self.admin

        # call relock action on the queryset
        qs = AccountLock.objects.filter(pk=al.pk)
        admin_instance.relock_selected_and_notify(request, qs)

        al.refresh_from_db()
        self.assertTrue(al.active)
        self.assertGreaterEqual(al.attempts, 1)

        # an email should have been sent to the user
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('has been locked', mail.outbox[0].subject or mail.outbox[0].body)

    def test_expire_locks_command(self):
        # create an active lock that expired in the past
        past = timezone.now() - timedelta(hours=1)
        al = AccountLock.objects.create(identifier='expired@example.com', active=True, expires_at=past, attempts=2)

        # call the expire_locks management command
        call_command('expire_locks')

        al.refresh_from_db()
        self.assertFalse(al.active)

        # mail to admins should have been sent
        self.assertGreaterEqual(len(mail.outbox), 1)
        # last message should contain the identifier
        found = any('expired@example.com' in (m.body or '') for m in mail.outbox)
        self.assertTrue(found)
