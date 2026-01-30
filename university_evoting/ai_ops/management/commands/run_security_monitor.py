import json
from django.core.management.base import BaseCommand
from django.utils import timezone
from ai_ops.providers import get_provider
from ai_ops.models import SecurityAlert
from audit.models import AuditLog


class Command(BaseCommand):
    help = "Scan recent audit logs for anomalies and create security alerts."

    def add_arguments(self, parser):
        parser.add_argument('--minutes', type=int, default=30, help='Lookback window in minutes')

    def handle(self, *args, **options):
        minutes = options['minutes']
        since = timezone.now() - timezone.timedelta(minutes=minutes)
        logs = list(
            AuditLog.objects.filter(created_at__gte=since)
            .values('action', 'message', 'user_id', 'ip_address', 'created_at')
        )
        provider = get_provider()
        alerts = provider.analyze_security(logs)
        created = 0
        for a in alerts:
            SecurityAlert.objects.create(
                severity=a['severity'],
                title=a['title'],
                description=a['description'],
                metadata=a.get('metadata', {}),
                detected_by=a.get('detected_by', 'rule'),
            )
            created += 1
        self.stdout.write(self.style.SUCCESS(f"Created {created} alerts (window {minutes}m)"))
