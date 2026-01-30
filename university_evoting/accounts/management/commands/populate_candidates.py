from django.core.management.base import BaseCommand
from elections.models import Candidate, Position


class Command(BaseCommand):
    help = 'Populate database with test candidates'

    def handle(self, *args, **options):
        candidates_data = [
            {"name": "Sarah Johnson", "position_id": 1, "approved": True},
            {"name": "Michael Chen", "position_id": 2, "approved": True},
            {"name": "Emma Williams", "position_id": 3, "approved": False},
            {"name": "David Okafor", "position_id": 4, "approved": False},
            {"name": "Jessica Martinez", "position_id": 5, "approved": True},
            {"name": "James Wilson", "position_id": 6, "approved": False},
            {"name": "Lisa Anderson", "position_id": 7, "approved": True},
            {"name": "Robert Taylor", "position_id": 8, "approved": False},
            {"name": "Dr. Patricia Brown", "position_id": 9, "approved": True},
            {"name": "Dr. Kevin Lee", "position_id": 10, "approved": True},
        ]

        existing = Candidate.objects.count()
        self.stdout.write(f"Existing candidates: {existing}")

        created_count = 0
        for data in candidates_data:
            position = Position.objects.get(id=data['position_id'])
            candidate, created = Candidate.objects.get_or_create(
                name=data['name'],
                position=position,
                defaults={'approved': data['approved']}
            )
            if created:
                created_count += 1
                status = "✓ Approved" if data['approved'] else "◯ Pending"
                self.stdout.write(f"✓ Added: {data['name']} ({position.name}) - {status}")

        total = Candidate.objects.count()
        self.stdout.write(self.style.SUCCESS(f'\n✓ Created {created_count} new candidates'))
        self.stdout.write(self.style.SUCCESS(f'Total candidates now: {total}'))
