from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.mail import mail_admins

from accounts.models import AccountLock


class Command(BaseCommand):
    help = 'Expire old AccountLock entries (set active=False) and notify admins of expired locks.'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', dest='dry_run', help='Show what would be expired without changing data')
        parser.add_argument('--since', type=str, help='Only expire locks that expired at or before this ISO datetime (optional)')

    def handle(self, *args, **options):
        now = timezone.now()
        cutoff = now
        if options.get('since'):
            try:
                cutoff = timezone.datetime.fromisoformat(options['since'])
                if timezone.is_naive(cutoff):
                    cutoff = timezone.make_aware(cutoff)
            except Exception as exc:
                self.stderr.write(f'Invalid --since value: {exc}')
                return

        qs = AccountLock.objects.filter(active=True, expires_at__isnull=False, expires_at__lte=cutoff)
        if not qs.exists():
            self.stdout.write('No expired active locks found')
            return

        identifiers = [str(al.identifier) for al in qs]
        self.stdout.write(f'Found {qs.count()} expired active locks:')
        for idn in identifiers:
            self.stdout.write(f' - {idn}')

        if options.get('dry_run'):
            self.stdout.write('Dry run; no changes made')
            return

        expired = []
        for al in qs:
            al.active = False
            al.save(update_fields=['active'])
            expired.append(al.identifier)
            # best-effort: clear cache keys
            try:
                from django.core.cache import cache
                cache.delete(f'fail:user:{al.identifier}')
                cache.delete(f'lock:user:{al.identifier}')
            except Exception:
                pass

        # Notify admins with the list
        subject = f'AccountLock expiry report: {len(expired)} unlocked'
        message = 'The following account identifiers had locks expire and were cleared by the expiry job:\n\n'
        message += '\n'.join(expired)
        try:
            mail_admins(subject, message, fail_silently=True)
        except Exception:
            # best-effort; don't fail the command if mails can't be sent
            pass

        self.stdout.write(f'Expired {len(expired)} lock(s) and notified admins')
