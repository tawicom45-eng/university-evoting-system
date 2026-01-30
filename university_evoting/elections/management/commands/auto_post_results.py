"""
Management command to auto-post election results when voting ends.
Usage: python manage.py auto_post_results
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from elections.models import Election
from elections.timeline_utils import auto_post_results_on_timeline_completion


class Command(BaseCommand):
    help = 'Automatically post results for elections where voting has ended'

    def add_arguments(self, parser):
        parser.add_argument(
            '--election-id',
            type=int,
            help='Post results for a specific election ID',
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Enable verbose output',
        )

    def handle(self, *args, **options):
        election_id = options.get('election_id')
        verbose = options.get('verbose', False)

        if election_id:
            try:
                election = Election.objects.get(id=election_id)
                if election.can_auto_post_results():
                    election.post_results()
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ Results posted for election: {election.name}'
                        )
                    )
                elif election.results_posted:
                    self.stdout.write(
                        self.style.WARNING(
                            f'⚠ Results already posted for: {election.name}'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(
                            f'⏳ Voting still in progress for: {election.name}'
                        )
                    )
            except Election.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'✗ Election with ID {election_id} not found')
                )
        else:
            result = auto_post_results_on_timeline_completion()
            
            if result['success']:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"\n✓ Auto-post results completed:\n"
                        f"  - Total processed: {result['total_processed']}\n"
                        f"  - Posted: {result['posted_count']}\n"
                        f"  - Failed: {result['failed_count']}"
                    )
                )
                
                if result.get('failed_elections') and verbose:
                    self.stdout.write("\nFailed elections:")
                    for failed in result['failed_elections']:
                        self.stdout.write(
                            self.style.ERROR(
                                f"  - {failed['election_name']}: {failed['error']}"
                            )
                        )
            else:
                self.stdout.write(
                    self.style.ERROR(f"\n✗ Error: {result.get('error', 'Unknown error')}")
                )
