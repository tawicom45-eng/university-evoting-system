#!/usr/bin/env python
"""
Script to create 100 users with different roles and emails.
Run via: python manage.py shell < create_users.py
"""

from django.contrib.auth import get_user_model
from django.db import transaction
from accounts.models import UserRole

User = get_user_model()

# Define role distribution
roles = ['student', 'student', 'student', 'student', 'student',  # 50%
         'election_officer', 'election_officer', 'election_officer',  # 15%
         'committee_member', 'committee_member', 'committee_member',  # 15%
         'admin', 'admin', 'admin']  # 20%

role_names = ['student'] * 50 + ['election_officer'] * 15 + ['committee_member'] * 15 + ['admin'] * 20

print("Creating 100 users with different roles...")

with transaction.atomic():
    created = 0
    for i in range(1, 101):
        username = f'user{i:03d}'
        email = f'user{i:03d}@university.edu'
        role = role_names[i - 1]
        
        # Skip if user already exists
        if User.objects.filter(username=username).exists():
            print(f"  ✓ User {username} already exists")
            continue
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password='TestPassword123!',
            first_name=f'User{i}',
            last_name=f'Test',
        )
        
        # Set role if UserRole model exists
        try:
            user_role, created_role = UserRole.objects.get_or_create(
                user=user,
                defaults={'role': role}
            )
            if not created_role:
                user_role.role = role
                user_role.save()
        except Exception as e:
            print(f"  ⚠ Could not set role for {username}: {e}")
        
        created += 1
        if i % 20 == 0:
            print(f"  ✓ Created {i}/100 users...")

print(f"\n✓ Successfully created {created} users!")
print(f"  - 50 students (user001-user050)")
print(f"  - 15 election officers (user051-user065)")
print(f"  - 15 committee members (user066-user080)")
print(f"  - 20 admins (user081-user100)")
print(f"\nAll users have password: TestPassword123!")
