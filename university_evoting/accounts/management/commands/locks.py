from django.core.management.base import BaseCommand, CommandError
from accounts.models import AccountLock
from django.utils import timezone
from datetime import timedelta


class Command(BaseCommand):
    help = 'Manage account locks. Use --list to show locks, --clear to remove locks.'

    def add_arguments(self, parser):
        parser.add_argument('--list', action='store_true', dest='list', help='List current locks')
        parser.add_argument('--clear', action='store_true', dest='clear', help='Clear locks')
        parser.add_argument('--identifier', type=str, help='Identifier to target (email or student id)')
        parser.add_argument('--all', action='store_true', dest='all', help='Affect all locks (with --clear or --relock)')
        parser.add_argument('--export', type=str, help='Export locks to CSV file path')
        parser.add_argument('--relock', action='store_true', dest='relock', help='Re-enable (re-lock) accounts')
        parser.add_argument('--duration', type=int, help='Lock duration seconds when re-locking (optional)')

    def handle(self, *args, **options):
        if not options['list'] and not options['clear'] and not options.get('export') and not options.get('relock'):
            raise CommandError('Specify --list, --clear, --export or --relock')

        identifier = options.get('identifier')

        if options['list']:
            qs = AccountLock.objects.all().order_by('-locked_at')
            if identifier:
                qs = qs.filter(identifier__iexact=identifier)
            if not qs.exists():
                self.stdout.write('No matching locks')
                return
            for al in qs:
                self.stdout.write(f"{al.id}: {al.identifier} active={al.active} attempts={al.attempts} locked_at={al.locked_at} expires_at={al.expires_at} reason={al.reason}")
            return

        # export CSV if requested
        if options.get('export'):
            import csv
            path = options.get('export')
            qs = AccountLock.objects.all().order_by('-locked_at')
            if identifier:
                qs = qs.filter(identifier__iexact=identifier)
            with open(path, 'w', newline='', encoding='utf-8') as fh:
                writer = csv.writer(fh)
                writer.writerow(['id','identifier','active','attempts','locked_at','expires_at','reason'])
                for al in qs:
                    writer.writerow([al.id, al.identifier, al.active, al.attempts, al.locked_at.isoformat() if al.locked_at else '', al.expires_at.isoformat() if al.expires_at else '', al.reason])
            self.stdout.write(f'Exported {qs.count()} locks to {path}')
            return
            return

        if options['clear']:
            if options['all']:
                count, _ = AccountLock.objects.filter(active=True).update(active=False)
                self.stdout.write(f'Cleared {count} active locks')
                return

            if not identifier:
                raise CommandError('Specify --identifier or --all with --clear')

            updated = AccountLock.objects.filter(identifier__iexact=identifier, active=True).update(active=False)
            self.stdout.write(f'Cleared {updated} locks for {identifier}')
            return

        if options.get('relock'):
            duration = options.get('duration')
            if options['all']:
                qs = AccountLock.objects.all()
            else:
                if not identifier:
                    raise CommandError('Specify --identifier or --all with --relock')
                qs = AccountLock.objects.filter(identifier__iexact=identifier)

            now = timezone.now()
            updated = 0
            for al in qs:
                al.active = True
                if duration:
                    al.expires_at = now + timedelta(seconds=duration)
                al.save()
                updated += 1
            self.stdout.write(f'Re-locked {updated} entries')