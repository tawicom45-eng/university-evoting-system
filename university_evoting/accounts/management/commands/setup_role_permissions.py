from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.apps import apps

ROLE_PERMISSIONS = {
    'admin': {
        # admin -> broad permissions: all permissions on key apps
        'apps': ['auth', 'accounts', 'elections', 'voting', 'reports'],
        'perms': ['add', 'change', 'delete', 'view']
    },
    'staff': {
        'apps': ['accounts', 'reports'],
        'perms': ['view', 'change']
    },
    'committee': {
        'apps': ['elections', 'voting'],
        'perms': ['view', 'change']
    },
    'candidate': {
        'apps': ['elections'],
        'perms': ['view']
    },
    'whistleblower': {
        'apps': ['reports'],
        'perms': ['add', 'view']
    }
}

class Command(BaseCommand):
    help = 'Create groups for roles and assign basic permissions based on ROLE_PERMISSIONS'

    def handle(self, *args, **options):
        for role, spec in ROLE_PERMISSIONS.items():
            grp, created = Group.objects.get_or_create(name=role.capitalize())
            self.stdout.write(self.style.SUCCESS(f"Ensured group {grp.name}"))
            # collect permissions
            perms = []
            for app_label in spec.get('apps', []):
                try:
                    app_config = apps.get_app_config(app_label)
                except LookupError:
                    # skip missing apps
                    continue
                models = app_config.get_models()
                for model in models:
                    for p in spec.get('perms', []):
                        codename = f"{p}_{model._meta.model_name}"
                        try:
                            perm = Permission.objects.get(content_type__app_label=app_label, codename=codename)
                            perms.append(perm)
                        except Permission.DoesNotExist:
                            continue
            if perms:
                grp.permissions.set(perms)
                self.stdout.write(self.style.SUCCESS(f"Assigned {len(perms)} permissions to {grp.name}"))
            else:
                self.stdout.write(self.style.WARNING(f"No permissions found for {grp.name} (apps may be missing)"))
        self.stdout.write(self.style.SUCCESS('Role-permission setup complete'))
