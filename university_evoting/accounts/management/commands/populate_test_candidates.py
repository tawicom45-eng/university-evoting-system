from django.core.management.base import BaseCommand
from django.utils import timezone
from elections.models import Election, Position, Candidate
from datetime import timedelta

class Command(BaseCommand):
    help = 'Populate database with test candidates and elections'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting to populate test data...'))

        # Create test elections
        elections_data = [
            {
                'name': 'Presidential Election 2026',
                'description': 'Annual presidential election for student body leadership',
                'days_offset': 30,
            },
            {
                'name': 'Student Leadership Referendum',
                'description': 'Referendum on student leadership initiatives',
                'days_offset': 45,
            },
            {
                'name': 'Faculty Senate Elections',
                'description': 'Faculty senate representative elections',
                'days_offset': 60,
            },
        ]

        elections = {}
        for election_data in elections_data:
            election, created = Election.objects.get_or_create(
                name=election_data['name'],
                defaults={
                    'description': election_data['description'],
                    'start_time': timezone.now(),
                    'end_time': timezone.now() + timedelta(days=election_data['days_offset']),
                    'is_published': True,
                }
            )
            elections[election_data['name']] = election
            status = "Created" if created else "Already exists"
            self.stdout.write(self.style.SUCCESS(f'✓ {status}: {election.name}'))

        # Create positions for each election
        positions_data = {
            'Presidential Election 2026': ['President', 'Vice President (Finance)', 'Treasurer', 'Secretary', 'Trustee'],
            'Student Leadership Referendum': ['Lead Representative', 'Co-Representative', 'Finance Officer'],
            'Faculty Senate Elections': ['Senate Chair', 'Vice Chair', 'Secretary', 'Treasurer'],
        }

        positions = {}
        for election_name, position_names in positions_data.items():
            election = elections[election_name]
            for pos_name in position_names:
                position, created = Position.objects.get_or_create(
                    election=election,
                    name=pos_name,
                )
                positions[f'{election_name}_{pos_name}'] = position
                status = "Created" if created else "Already exists"
                self.stdout.write(self.style.SUCCESS(f'  ✓ {status}: {pos_name} ({election.name})'))

        # Create test candidates
        candidates_data = [
            {
                'election': 'Presidential Election 2026',
                'position': 'President',
                'name': 'James Davis',
                'email': 'james.davis@university.edu',
                'bio': 'Computer Science student with 3 years of leadership experience. Passionate about student welfare and academic excellence.',
                'approved': True,
                'manifesto_url': '',
            },
            {
                'election': 'Presidential Election 2026',
                'position': 'Vice President (Finance)',
                'name': 'Sarah Mitchell',
                'email': 'sarah.mitchell@university.edu',
                'bio': 'Business administration student with financial management expertise. Committed to transparent budget allocation.',
                'approved': True,
                'manifesto_url': '',
            },
            {
                'election': 'Presidential Election 2026',
                'position': 'Treasurer',
                'name': 'Robert Chen',
                'email': 'robert.chen@university.edu',
                'bio': 'Economics major with auditing background. Ready to bring financial accountability to student affairs.',
                'approved': False,
                'manifesto_url': '',
            },
            {
                'election': 'Presidential Election 2026',
                'position': 'Secretary',
                'name': 'Amanda Johnson',
                'email': 'amanda.johnson@university.edu',
                'bio': 'Communications specialist with event management experience. Advocate for student voice and transparency.',
                'approved': True,
                'manifesto_url': '',
            },
            {
                'election': 'Presidential Election 2026',
                'position': 'Trustee',
                'name': 'Marcus Lee',
                'email': 'marcus.lee@university.edu',
                'bio': 'Law student focused on student rights and governance. Dedicated to institutional reform.',
                'approved': False,
                'manifesto_url': '',
            },
            {
                'election': 'Student Leadership Referendum',
                'position': 'Lead Representative',
                'name': 'Emily Rodriguez',
                'email': 'emily.rodriguez@university.edu',
                'bio': 'Environmental science student promoting sustainability initiatives.',
                'approved': True,
                'manifesto_url': '',
            },
            {
                'election': 'Faculty Senate Elections',
                'position': 'Senate Chair',
                'name': 'Dr. Michael Thompson',
                'email': 'michael.thompson@university.edu',
                'bio': 'Senior faculty member with 15 years of academic leadership.',
                'approved': True,
                'manifesto_url': '',
            },
        ]

        for candidate_data in candidates_data:
            position_key = f'{candidate_data["election"]}_{candidate_data["position"]}'
            position = positions[position_key]

            candidate, created = Candidate.objects.get_or_create(
                position=position,
                name=candidate_data['name'],
                defaults={
                    'approved': candidate_data['approved'],
                }
            )
            status = "Created" if created else "Already exists"
            approval_status = "✓ Approved" if candidate_data['approved'] else "⏳ Pending"
            self.stdout.write(
                self.style.SUCCESS(f'  ✓ {status}: {candidate.name} - {candidate_data["position"]} ({approval_status})')
            )

        self.stdout.write(self.style.SUCCESS('\n✓ Test data population completed successfully!'))
