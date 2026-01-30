from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()

with transaction.atomic():
    print('Deleting all existing users...')
    User.objects.all().delete()

    specs = [
        ('superuser', 'super@example.com', 'SuperPass!23', 'SUPER001', True, True),
        ('admin', 'admin@example.com', 'AdminPass123!', 'ADMIN001', False, True),
        ('staff', 'staff@example.com', 'StaffPass123!', 'STAFF001', False, True),
        ('student', 'student@example.com', 'StudentPass123!', 'STUDENT001', False, False),
    ]

    created = []
    for username, email, password, institution_id, is_super, is_staff in specs:
        u = User.objects.create(username=username, email=email, institution_id=institution_id, is_superuser=is_super, is_staff=is_staff)
        u.set_password(password)
        u.save()
        created.append((username, email, password, institution_id, is_super, is_staff))
        print('CREATED', username, 'institution_id=', institution_id, 'is_superuser=', is_super, 'is_staff=', is_staff)

    print('\nSummary: created %d users' % len(created))
