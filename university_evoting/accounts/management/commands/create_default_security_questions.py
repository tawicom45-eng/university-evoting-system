from django.core.management.base import BaseCommand
from accounts.models import SecurityQuestion

DEFAULT_QUESTIONS = [
    'What was the name of your first school?',
    "What is your mother's maiden name?",
    'What city were you born in?',
    'What was your childhood nickname?',
    'What is the name of your first pet?',
    'What was the make of your first car?',
    "What is your favorite teacher's name?",
    'In what town or city did your parents meet?',
    'What was the name of your elementary school?',
    'What is the name of the street you grew up on?'
]


class Command(BaseCommand):
    help = 'Create default security verification questions (10)'

    def handle(self, *args, **options):
        created = 0
        for i, q in enumerate(DEFAULT_QUESTIONS):
            obj, was_created = SecurityQuestion.objects.get_or_create(text=q, defaults={'order': i+1, 'active': True})
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f'Created {created} security questions (or already present)'))
