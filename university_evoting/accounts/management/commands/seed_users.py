import random
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from accounts.models import Profile


class Command(BaseCommand):
    help = "Seed the database with users until we reach a target count (default 1000)."

    def add_arguments(self, parser):
        parser.add_argument('--target', type=int, default=1000, help='Total users desired')
        parser.add_argument('--password', type=str, default='TempPass123!', help='Password to set')

    def handle(self, *args, **options):
        target = options['target']
        password = make_password(options['password'])

        User = get_user_model()
        existing_total = User.objects.count()
        to_create = max(0, target - existing_total)

        if to_create == 0:
            self.stdout.write(self.style.SUCCESS(f"Already have {existing_total} users (>= {target}). Nothing to do."))
            return

        # Ensure role counts within the new batch: 2 admins, 10 staff, 50 candidates (students), rest students
        batch_admins = min(2, to_create)
        batch_staff = min(10, max(0, to_create - batch_admins))
        batch_candidates = min(50, max(0, to_create - batch_admins - batch_staff))
        batch_students = to_create - batch_admins - batch_staff - batch_candidates

        def mk_user(username, email, role, student_id=None, is_staff=False, is_superuser=False):
            user = User(username=username, email=email, password=password,
                        is_staff=is_staff, is_superuser=is_superuser)
            user.save()
            Profile.objects.create(user=user, role=role, student_id=student_id)

        # Admins
        for i in range(batch_admins):
            n = existing_total + i + 1
            mk_user(
                username=f"admin{n}",
                email=f"admin{n}@example.edu",
                role="admin",
                student_id=None,
                is_staff=True,
                is_superuser=True,
            )

        offset = batch_admins
        # Staff
        for i in range(batch_staff):
            n = existing_total + offset + i + 1
            mk_user(
                username=f"staff{n}",
                email=f"staff{n}@example.edu",
                role="staff",
                student_id=None,
                is_staff=True,
                is_superuser=False,
            )

        offset += batch_staff
        # Candidates (stored as students but student_id prefixed for easy targeting)
        for i in range(batch_candidates):
            n = existing_total + offset + i + 1
            mk_user(
                username=f"cand{n}",
                email=f"cand{n}@example.edu",
                role="student",
                student_id=f"CAND-{n:05d}",
                is_staff=False,
                is_superuser=False,
            )

        offset += batch_candidates
        # Remaining students (voters)
        for i in range(batch_students):
            n = existing_total + offset + i + 1
            mk_user(
                username=f"student{n}",
                email=f"student{n}@example.edu",
                role="student",
                student_id=f"STD-{n:05d}",
                is_staff=False,
                is_superuser=False,
            )

        self.stdout.write(self.style.SUCCESS(
            f"Created {to_create} users (admins {batch_admins}, staff {batch_staff}, candidates {batch_candidates}, students {batch_students}). "
            f"Total users now: {User.objects.count()}"
        ))
