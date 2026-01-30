#!/usr/bin/env python3
import os
import sys
from datetime import timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'evoting_system.settings')

import django
django.setup()

from django.template.loader import render_to_string
from django.utils.timezone import now
from django.conf import settings

# Try to import model (best-effort)
try:
    from accounts.models_password_reset import PasswordResetCode
except Exception:
    try:
        from accounts.models import PasswordResetCode
    except Exception:
        PasswordResetCode = None

identifier = 'student@university.edu'
recipient = identifier
code = '123456'
duration = getattr(settings, 'PASSWORD_RESET_CODE_TTL', 120)
expires_at = now() + timedelta(seconds=duration)

# Optionally persist a PasswordResetCode (best-effort)
if PasswordResetCode is not None:
    try:
        PasswordResetCode.objects.create(code=code, identifier=identifier.lower(), expires_at=expires_at)
    except Exception:
        pass

context = {
    'code': code,
    'recipient': recipient,
    'request_ip': '127.0.0.1',
    'expires_at': expires_at,
    'duration': duration,
    'request_time': now(),
}

text_body = render_to_string('accounts/email.txt', context)
html_body = render_to_string('accounts/email.html', context)

print('---TEXT EMAIL START---')
print(text_body)
print('---TEXT EMAIL END---')
print('---HTML EMAIL START---')
print(html_body)
print('---HTML EMAIL END---')
