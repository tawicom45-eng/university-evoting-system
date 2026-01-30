"""
Management command to automatically unsuspend users whose suspension period has expired.

Usage:
    python manage.py process_suspension_expirations
    python manage.py process_suspension_expirations --dry-run
    python manage.py process_suspension_expirations --verbose
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import Profile, SuspensionLog
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Process suspension expirations and automatically unsuspend users'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be unsuspended without making changes',
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Print detailed information about the process',
        )

    def handle(self, *args, **options):
        dry_run = options.get('dry_run', False)
        verbose = options.get('verbose', False)

        if verbose:
            self.stdout.write(self.style.SUCCESS('Starting suspension expiration process...'))

        # Get all currently suspended users whose suspension has expired
        now = timezone.now()
        expired_suspensions = Profile.objects.filter(
            is_suspended=True,
            suspension_until__isnull=False,
            suspension_until__lte=now
        )

        count = expired_suspensions.count()

        if count == 0:
            self.stdout.write(self.style.SUCCESS('No expired suspensions found.'))
            return

        self.stdout.write(
            self.style.WARNING(f'Found {count} user(s) with expired suspensions.')
        )

        if dry_run:
            self.stdout.write(self.style.WARNING('(DRY RUN - No changes will be made)'))
            self.stdout.write('')

        # Process each expired suspension
        unsuspended_count = 0
        errors = []

        for profile in expired_suspensions:
            try:
                user = profile.user
                suspension_until = profile.suspension_until

                if verbose:
                    self.stdout.write(
                        f'  • Processing {user.username} (suspended until {suspension_until})'
                    )

                if not dry_run:
                    # Unsuspend the user
                    profile.unsuspend(reason='Automatic unsuspension - suspension period expired')
                    unsuspended_count += 1

                    if verbose:
                        self.stdout.write(
                            self.style.SUCCESS(f'    ✓ Unsuspended {user.username}')
                        )
                else:
                    # Dry run - just count
                    unsuspended_count += 1
                    if verbose:
                        self.stdout.write(
                            f'    [DRY RUN] Would unsuspend {user.username}'
                        )

            except Exception as e:
                error_msg = f'Error processing {profile.user.username}: {str(e)}'
                errors.append(error_msg)
                if verbose:
                    self.stdout.write(self.style.ERROR(f'    ✗ {error_msg}'))
                logger.error(error_msg)

        # Print summary
        self.stdout.write('')
        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    f'[DRY RUN] Would have unsuspended {unsuspended_count} user(s)'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully unsuspended {unsuspended_count} user(s)'
                )
            )

        if errors:
            self.stdout.write('')
            self.stdout.write(self.style.ERROR(f'Errors encountered: {len(errors)}'))
            for error in errors:
                self.stdout.write(self.style.ERROR(f'  • {error}'))

        # Print suspension statistics
        if verbose:
            self.stdout.write('')
            self.stdout.write(self.style.SUCCESS('=== Suspension Statistics ==='))
            active_suspensions = Profile.objects.filter(is_suspended=True).count()
            self.stdout.write(f'Currently suspended users: {active_suspensions}')
            
            suspension_logs = SuspensionLog.objects.filter(is_active=True).count()
            self.stdout.write(f'Active suspension logs: {suspension_logs}')
            
            total_suspensions = SuspensionLog.objects.count()
            self.stdout.write(f'Total suspension history: {total_suspensions}')
