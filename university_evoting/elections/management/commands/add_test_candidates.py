from django.core.management.base import BaseCommand
from elections.models import Candidate, Position, Election


class Command(BaseCommand):
    help = 'Add 10 test candidates to the database'

    def handle(self, *args, **options):
        # Get all positions
        positions = list(Position.objects.all())
        
        if not positions:
            self.stdout.write(self.style.ERROR('No positions found. Create positions first.'))
            return
        
        # Test candidate data
        candidates_data = [
            {'name': 'James Davis', 'position_idx': 0, 'approved': True},
            {'name': 'Sarah Mitchell', 'position_idx': 1, 'approved': True},
            {'name': 'Robert Chen', 'position_idx': 2, 'approved': False},
            {'name': 'Amanda Johnson', 'position_idx': 3, 'approved': True},
            {'name': 'Marcus Lee', 'position_idx': 4, 'approved': False},
            {'name': 'Emily Rodriguez', 'position_idx': 5, 'approved': True},
            {'name': 'Dr. Michael Thompson', 'position_idx': 6, 'approved': True},
            {'name': 'Jessica Chen', 'position_idx': 7, 'approved': True},
            {'name': 'David Williams', 'position_idx': 8, 'approved': False},
            {'name': 'Lisa Anderson', 'position_idx': 9, 'approved': True},
        ]
        
        created_count = 0
        for candidate_data in candidates_data:
            position_idx = candidate_data['position_idx'] % len(positions)
            position = positions[position_idx]
            
            # Check if candidate already exists
            if Candidate.objects.filter(name=candidate_data['name'], position=position).exists():
                self.stdout.write(self.style.WARNING(f'Candidate {candidate_data["name"]} already exists for {position.name}'))
                continue
            
            candidate = Candidate.objects.create(
                name=candidate_data['name'],
                position=position,
                approved=candidate_data['approved'],
                user=None
            )
            
            created_count += 1
            status = 'Approved' if candidate_data['approved'] else 'Pending'
            self.stdout.write(
                self.style.SUCCESS(
                    f'✓ Created candidate: {candidate_data["name"]} - {position.name} ({status})'
                )
            )
        
        self.stdout.write(self.style.SUCCESS(f'\n✓ Successfully added {created_count} candidates'))
