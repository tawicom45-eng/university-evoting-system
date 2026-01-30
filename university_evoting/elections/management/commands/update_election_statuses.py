from django.core.management.base import BaseCommand
from django.utils import timezone
from elections.models import Election


class Command(BaseCommand):
    help = 'Update election statuses based on current time. Mark elections as completed when deadline passes.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--election-id',
            type=int,
            help='Update specific election by ID',
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Print detailed status updates',
        )
        parser.add_argument(
            '--mark-completed',
            action='store_true',
            help='Only update elections that should be marked as completed',
        )

    def handle(self, *args, **options):
        election_id = options.get('election_id')
        verbose = options.get('verbose', False)
        mark_completed_only = options.get('mark_completed', False)

        # Get elections to update
        query = Election.objects.all()
        if election_id:
            query = query.filter(id=election_id)

        if mark_completed_only:
            now = timezone.now()
            query = query.filter(end_time__lt=now, status__in=['active', 'upcoming'])

        total_elections = query.count()
        updated_count = 0
        no_change_count = 0

        if verbose:
            self.stdout.write(f"Processing {total_elections} election(s)...")

        for election in query:
            old_status = election.status
            changed = election.update_status()

            if changed:
                updated_count += 1
                if verbose:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"✓ {election.name}: {old_status} → {election.status}"
                        )
                    )
            else:
                no_change_count += 1
                if verbose:
                    self.stdout.write(
                        f"- {election.name}: {election.status} (no change)"
                    )

        # Print summary
        self.stdout.write(self.style.SUCCESS(f"\n=== Status Update Summary ==="))
        self.stdout.write(f"Total processed: {total_elections}")
        self.stdout.write(self.style.SUCCESS(f"Updated: {updated_count}"))
        self.stdout.write(f"No change: {no_change_count}")

        # Show status breakdown
        status_counts = {
            'active': Election.objects.filter(status='active').count(),
            'upcoming': Election.objects.filter(status='upcoming').count(),
            'completed': Election.objects.filter(status='completed').count(),
        }

        self.stdout.write(f"\n=== Current Status Breakdown ===")
        self.stdout.write(f"Active: {status_counts['active']}")
        self.stdout.write(f"Upcoming: {status_counts['upcoming']}")
        self.stdout.write(f"Completed: {status_counts['completed']}")

        if updated_count > 0:
            self.stdout.write(self.style.SUCCESS("\n✓ Election statuses updated successfully!"))
        else:
            self.stdout.write("No elections needed status updates.")
