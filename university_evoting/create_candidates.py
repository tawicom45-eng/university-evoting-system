#!/usr/bin/env python
"""
Script to create 10 candidates with different positions.
Run via: python manage.py shell < create_candidates.py
"""

from django.db import transaction
from elections.models import Candidate, Position
from accounts.models import User

print("Creating 10 candidates with different positions...")

# Define candidate data (name, position_name, bio)
candidates_data = [
    ("Alice Johnson", "President", "Computer Science Major, passionate about student governance"),
    ("Bob Smith", "Vice President", "Engineering Student, dedicated to campus improvement"),
    ("Carol White", "Treasurer", "Business Major, experienced in financial management"),
    ("David Lee", "Secretary", "Liberal Arts Student, organized and detail-oriented"),
    ("Emily Brown", "Academic Rep", "Science Major, focused on academic excellence"),
    ("Frank Davis", "Social Chair", "Communications Major, event planning enthusiast"),
    ("Grace Wilson", "Diversity Officer", "Sociology Major, advocate for inclusion"),
    ("Henry Martinez", "Sports Rep", "Athletics Department Liaison, varsity athlete"),
    ("Iris Taylor", "Technology Officer", "Computer Science Major, tech innovator"),
    ("Jack Anderson", "Sustainability Officer", "Environmental Science Major, green initiatives"),
]

with transaction.atomic():
    created_count = 0
    
    for idx, (name, position_name, bio) in enumerate(candidates_data, 1):
        # Get or create position
        position, pos_created = Position.objects.get_or_create(
            name=position_name,
            defaults={'description': f'{position_name} position for student government'}
        )
        
        # Create candidate
        try:
            candidate = Candidate.objects.create(
                name=name,
                position=position,
                bio=bio,
                is_active=True,
            )
            created_count += 1
            print(f"  ✓ Created candidate {idx}/10: {name} ({position_name})")
        except Exception as e:
            print(f"  ✗ Error creating candidate {name}: {e}")

print(f"\n✓ Successfully created {created_count} candidates!")
print("\nCandidates created:")
for idx, (name, position, _) in enumerate(candidates_data, 1):
    print(f"  {idx}. {name} - {position}")
