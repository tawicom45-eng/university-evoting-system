#!/usr/bin/env python3
"""Smoke test for the AJAX registration endpoint using Django test client.

Run from repository root: python3 university_evoting/scripts/smoke_test_register.py
"""
import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'evoting_system.settings')
django.setup()

from django.test import Client

def run():
    client = Client()
    payload = {
        'firstName': 'Smoke',
        'lastName': 'Tester',
        'studentId': 'U00000001',
        'email': 'smoke@university.edu',
        'department': 'computer_science',
        'year': 'year_1',
        'password': 'Str0ngP@ssword!',
        'confirmPassword': 'Str0ngP@ssword!',
        'terms': True,
    }

    resp = client.post('/api/register/', data=json.dumps(payload), content_type='application/json', HTTP_X_REQUESTED_WITH='XMLHttpRequest')
    print('Status:', resp.status_code)
    try:
        print('Body:', resp.json())
    except Exception:
        print('Body (raw):', resp.content.decode('utf-8', errors='replace'))

if __name__ == '__main__':
    run()
