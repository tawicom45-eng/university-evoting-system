from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group
from accounts.models import Profile

class Command(BaseCommand):
    help = 'Ensure a Django Group exists for each Profile.role and assign users to those groups'

    def handle(self, *args, **options):
        roles = set([r[0] for r in getattr(Profile, 'ROLE_CHOICES', [])])
        created = 0
        assigned = 0
        for role in roles:
            name = role.capitalize()
            g, g_created = Group.objects.get_or_create(name=name)
            if g_created:
                created += 1
        for p in Profile.objects.select_related('user').all():
            role_name = (p.role or 'student').capitalize()
            try:
                g = Group.objects.get(name=role_name)
                if g not in p.user.groups.all():
                    p.user.groups.add(g)
                    assigned += 1
            except Group.DoesNotExist:
                # should not happen since we created groups above
                continue
        self.stdout.write(self.style.SUCCESS(f'Groups created: {created}, users assigned to groups: {assigned}'))
