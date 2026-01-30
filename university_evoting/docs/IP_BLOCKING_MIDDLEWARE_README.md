IP Blocking & GeoBlocking Middleware

Overview

This project includes `GeoBlockingMiddleware` in `accounts/middleware.py` which:
- Uses `accounts.geolocation.GeoLocationService` to determine client IP country
- Checks explicit `BlockedIP` table entries to force blocking
- Redirects blocked requests to `/accounts/ip-blocked/`

Key behavior changes made:
- The middleware no longer excludes the login page by default — blocked IPs will be redirected to `/accounts/ip-blocked/` even if they try to access `/accounts/login/`.
- The geolocation check is cached and safe for local development IPs.

How to enable

1. Ensure `accounts` app is in `INSTALLED_APPS` and the `AccountsConfig.ready()` will import signals.

2. Add the middleware to `MIDDLEWARE` (order matters; insert after `django.middleware.security.SecurityMiddleware` and before session/csrf):

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'accounts.middleware.GeoBlockingMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    # ... rest of middleware
]
```

3. Optional settings you can add to `settings.py`:

```python
# Enable/disable IP blocking
IP_BLOCKING_ENABLED = True

# IPs to always allow (comma-separated list)
IP_BLOCKING_WHITELIST = ['127.0.0.1', '::1']

# Paths to exclude from blocking (defaults omit login to enforce redirect)
IP_BLOCKING_EXCLUDED_PATHS = [
    '/accounts/ip-blocked/',
    '/api/health/',
    '/static/',
    '/media/',
    '/api/password/reset/',
]
```

Database migration

We added two models: `SecurityQuestionSubmission` and `BlockedIP` in `accounts.models`.
Create and apply migrations:

```bash
cd /home/kipruto/Desktop/vote/university_evoting
python manage.py makemigrations accounts
python manage.py migrate
```

Admin & workflow

- `BlockedIP` and `SecurityQuestionSubmission` are registered in the admin UI. Admins can:
  - Review `SecurityQuestionSubmission` entries and mark them Approved/Rejected via actions or change status on the model form.
  - Add or remove `BlockedIP` records to explicitly block/unblock IP addresses.

When a submission is approved via admin:
- A post-save signal marks `profile.attributes['identity_verified'] = True` (best-effort).
- An approval email is sent to the user's `email` address.
- An SMS notification is logged (placeholder) — replace with a real provider in `accounts/signals.py`.

Developer notes

- In development, local IPs are considered "local" by `GeoLocationService.is_local_ip` and are not blocked.
- If you want to allow login while still showing the ip-blocked page, add `/accounts/login/` to `IP_BLOCKING_EXCLUDED_PATHS` in `settings.py`.
- Replace the SMS logger with a provider of your choice (Twilio/AWS SNS). See `accounts/signals.py` for the placeholder.

Testing

- Manual test flow:
  1. Create a `SecurityQuestionSubmission` via the UI (`/accounts/security-questions-verify/`).
  2. Confirm submission appears in admin.
  3. From admin, mark the submission as Approved.
  4. Confirm email is sent and SMS logged in application logs.
  5. Add your client IP to `BlockedIP` table and try accessing `/accounts/login/` — you should be redirected to `/accounts/ip-blocked/`.

If you want me to run migrations and a quick smoke test in the staging container, say the word and I will attempt it (I may use Docker Compose if that matches your development workflow).