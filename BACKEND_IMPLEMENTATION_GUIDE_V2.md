# Email Verification & Export API - Backend Implementation Guide

## Overview

This guide covers the complete backend implementation of two major features:

1. **Email Verification API** - Secure email verification with 6-digit OTP codes
2. **Export API** - Multi-format data export (CSV, Excel, PDF, JSON, XML)

## Table of Contents

1. [Installation & Setup](#installation--setup)
2. [Email Verification API](#email-verification-api)
3. [Export API](#export-api)
4. [Configuration](#configuration)
5. [Security](#security)
6. [Testing](#testing)
7. [Deployment](#deployment)

---

## Installation & Setup

### Step 1: Create API Views File

The main API views are located in: `accounts/api_views.py`

**Features:**
- Rate limiting decorator for abuse prevention
- Email verification with 6-digit OTP
- Multi-format export (CSV, Excel, PDF, JSON, XML)
- Secure CSRF protection
- Comprehensive error handling
- Cache-based code management

### Step 2: Create URL Configuration

API URLs are configured in: `accounts/api_urls.py`

**Includes:**
- `/api/auth/send-verification/` - Send verification email
- `/api/auth/verify-email/` - Verify email with code
- `/api/auth/resend-verification/` - Resend code
- `/api/exports/` - Export data
- `/api/exports/preview/` - Preview export
- `/api/exports/download/<filename>/` - Download file

### Step 3: Register API URLs in Main URL Configuration

Edit your main `evoting_system/urls.py`:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('accounts.api_urls')),  # Add this line
    # ... other URL patterns
]
```

### Step 4: Install Required Packages

```bash
pip install openpyxl reportlab
```

**Optional for specific features:**
- `openpyxl` - Required for Excel export
- `reportlab` - Required for PDF export

---

## Email Verification API

### 1. Send Verification Email

**Endpoint:** `POST /api/auth/send-verification/`

**Request:**
```json
{
    "email": "user@example.com"
}
```

**Response (Success - 200):**
```json
{
    "success": true,
    "message": "Verification code sent to your email",
    "email": "user@example.com",
    "expires_in": 600
}
```

**Response (Error - 400):**
```json
{
    "detail": "Valid email address required"
}
```

**Rate Limit:** 5 requests per 60 seconds

**Process Flow:**
1. Validate email format
2. Generate random 6-digit code
3. Store in cache (10 minutes expiration)
4. Send email with HTML template
5. Return success response

---

### 2. Verify Email Code

**Endpoint:** `POST /api/auth/verify-email/`

**Request:**
```json
{
    "email": "user@example.com",
    "code": "123456"
}
```

**Response (Success - 200):**
```json
{
    "success": true,
    "message": "Email verified successfully",
    "redirect_url": "/elections/",
    "verified_at": "2026-01-26T10:30:45.123456Z"
}
```

**Response (Invalid Code - 400):**
```json
{
    "detail": "Invalid code. 4 attempts remaining.",
    "attempts_remaining": 4
}
```

**Response (Too Many Attempts - 429):**
```json
{
    "detail": "Too many failed attempts. Try again later."
}
```

**Response (Expired - 410):**
```json
{
    "detail": "Verification code expired. Please request a new one."
}
```

**Rate Limit:** 5 requests per 60 seconds

**Security Features:**
- Failed attempt tracking (max 5)
- 15-minute lockout after 5 failures
- Code expiration after 10 minutes
- CSRF token verification
- Cookie-based CSRF protection

---

### 3. Resend Verification Code

**Endpoint:** `POST /api/auth/resend-verification/`

**Request:**
```json
{
    "email": "user@example.com"
}
```

**Response (Success - 200):**
```json
{
    "success": true,
    "message": "New verification code sent to your email",
    "expires_in": 600
}
```

**Response (Rate Limit - 429):**
```json
{
    "detail": "Please wait 60 seconds before requesting another code"
}
```

**Rate Limit:** 3 requests per 60 seconds (stricter than verify)

**Cooldown:** 60-second cooldown between resends

---

## Export API

### 1. Preview Export

**Endpoint:** `POST /api/exports/preview/`

**Request:**
```json
{
    "format": "csv",
    "data_type": "elections",
    "time_range": "all",
    "include_headers": true,
    "include_metadata": false,
    "include_timestamp": true
}
```

**Parameters:**
- `format`: `csv`, `excel`, `pdf`, `json`, `xml`
- `data_type`: `elections`, `voters`, `candidates`, `statistics`, `audit_log`
- `time_range`: `all`, `today`, `week`, `month`, `custom`
- `include_headers`: Include column headers (boolean)
- `include_metadata`: Include export metadata (boolean)
- `include_timestamp`: Include timestamp (boolean)

**Response (Success - 200):**
```json
{
    "success": true,
    "preview": "id,title,status,started,voters,votes_cast,participation\n1,Presidential Election 2026,Active,2026-01-20,5000,3500,70%",
    "rows_count": 2,
    "data_type": "elections",
    "format": "csv"
}
```

**Rate Limit:** 10 requests per 60 seconds

**Process:**
1. Generate sample data based on data_type
2. Format data according to export format
3. Return first 200 characters as preview
4. Include row count for information

---

### 2. Export Data

**Endpoint:** `POST /api/exports/`

**Request:**
```json
{
    "format": "csv",
    "data_type": "elections",
    "time_range": "month",
    "include_headers": true,
    "include_metadata": true,
    "include_timestamp": true
}
```

**Response (Success - 200):**
```json
{
    "success": true,
    "filename": "export_elections_20260126_103045.csv",
    "size": "1.2 MB",
    "size_bytes": 1258291,
    "download_url": "/api/exports/download/export_elections_20260126_103045.csv/",
    "format": "csv"
}
```

**Response (Error - 400):**
```json
{
    "detail": "Excel export requires openpyxl package"
}
```

**Rate Limit:** 5 requests per 60 seconds

**Supported Formats:**

| Format | MIME Type | Use Case | Requirements |
|--------|-----------|----------|--------------|
| CSV | text/csv | Universal compatibility | None |
| Excel | application/vnd.openxmlformats | Analysis, formulas | openpyxl |
| PDF | application/pdf | Distribution, printing | reportlab |
| JSON | application/json | APIs, integration | None |
| XML | application/xml | Complex structures | None |

**Features per Format:**

**CSV:**
- Simple comma-separated values
- Includes timestamp line if requested
- Metadata rows with line breaks
- Column headers
- All data types supported

**Excel:**
- Formatted cells with colors
- Header styling (green background)
- Proper column alignment
- Multiple sheets possible (future enhancement)
- Requires openpyxl

**PDF:**
- Professional table layout
- Colored headers
- Title and metadata sections
- Centered alignment
- Requires reportlab

**JSON:**
- Hierarchical structure
- Includes data_type field
- Optional metadata section
- Optional timestamp field
- Easy API integration

**XML:**
- Self-describing structure
- Hierarchical organization
- Metadata in tags
- Record-based format
- Extensible design

---

### 3. Download Export File

**Endpoint:** `GET /api/exports/download/<filename>/`

**Example:**
```
GET /api/exports/download/export_elections_20260126_103045.csv/
```

**Response (Success - 200):**
- File content with appropriate MIME type
- Content-Disposition header for download

**Response (Not Found - 404):**
```json
{
    "detail": "File not found or expired"
}
```

**File Retention:** 1 hour (cached)

---

## Configuration

### Django Settings (`settings.py`)

#### 1. Cache Configuration (Required)

For email verification rate limiting and export file caching, configure cache backend:

**Option A: Redis (Recommended)**
```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

**Option B: Database Cache**
```python
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'cache_table',
    }
}
```

Create cache table:
```bash
python manage.py createcachetable
```

**Option C: Memcached**
```python
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.memcached.MemcachedCache',
        'LOCATION': '127.0.0.1:11211',
    }
}
```

#### 2. Email Configuration (Required for verification)

```python
# Email backend configuration
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  # or your email provider
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'  # Use app-specific password
DEFAULT_FROM_EMAIL = 'noreply@evoting.edu'

# For development/testing, use console backend:
# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

#### 3. CSRF Configuration

```python
CSRF_COOKIE_SECURE = True  # In production
CSRF_COOKIE_HTTPONLY = True  # In production
CSRF_TRUSTED_ORIGINS = [
    'https://yourdomain.com',
]

MIDDLEWARE = [
    # ... other middleware
    'django.middleware.csrf.CsrfViewMiddleware',  # Must be included
]
```

#### 4. Session Configuration (Optional)

```python
SESSION_COOKIE_SECURE = True  # In production
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 1209600  # 2 weeks
```

### Template Configuration

Create email template: `accounts/templates/accounts/email_verification_email.html`

```html
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; }
        .container { max-width: 500px; margin: 0 auto; }
        .header { background: #0f172a; color: white; padding: 20px; text-align: center; }
        .content { padding: 20px; background: #f8fafc; }
        .code-box { 
            background: white; 
            padding: 20px; 
            text-align: center; 
            border-radius: 8px;
            border: 2px solid #10b981;
        }
        .code { 
            font-size: 32px; 
            font-weight: bold; 
            letter-spacing: 2px; 
            color: #10b981;
        }
        .footer { padding: 20px; text-align: center; color: #64748b; font-size: 12px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Email Verification</h1>
        </div>
        <div class="content">
            <p>Hello,</p>
            <p>Your verification code is:</p>
            <div class="code-box">
                <div class="code">{{ code }}</div>
            </div>
            <p>This code expires in {{ expires_in }}.</p>
            <p>If you didn't request this code, please ignore this email.</p>
        </div>
        <div class="footer">
            <p>&copy; 2026 University eVoting System. All rights reserved.</p>
        </div>
    </div>
</body>
</html>
```

---

## Security

### Rate Limiting

**Implementation:** IP-based rate limiting using cache keys

**Current Limits:**
- Send verification email: 5 per minute
- Verify email code: 5 per minute
- Resend code: 3 per minute (stricter)
- Preview export: 10 per minute
- Export data: 5 per minute
- Download: Unlimited (but file expires after 1 hour)

**Failed Attempt Protection:**
- 5 failed verification attempts → 15-minute lockout
- Tracked per email address
- Resets on successful verification

### CSRF Protection

- All API endpoints require CSRF token
- Token extracted from cookies
- Passed in `X-CSRFToken` header
- Enabled by Django middleware

### Input Validation

- Email format validation (@ symbol presence)
- Code format validation (6 digits only)
- Data type enum validation
- Format enum validation
- JSON parsing with try-catch

### Authentication

Export endpoints require:
- `@login_required` decorator
- User must be authenticated
- Can be extended with permission checks

### Data Security

- No sensitive data logged
- Cache entries expire automatically
- File downloads expire after 1 hour
- HTTPS recommended in production

---

## Testing

### Unit Tests

Create `accounts/tests/test_api.py`:

```python
from django.test import TestCase, Client
from django.core.cache import cache
import json

class EmailVerificationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.url_send = '/api/auth/send-verification/'
        self.url_verify = '/api/auth/verify-email/'
        self.email = 'test@example.com'
    
    def test_send_verification_email(self):
        """Test sending verification email"""
        response = self.client.post(
            self.url_send,
            data=json.dumps({'email': self.email}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['email'], self.email)
    
    def test_invalid_email(self):
        """Test invalid email format"""
        response = self.client.post(
            self.url_send,
            data=json.dumps({'email': 'invalid-email'}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
    
    def test_verify_email_correct_code(self):
        """Test verifying with correct code"""
        # First send
        self.client.post(
            self.url_send,
            data=json.dumps({'email': self.email}),
            content_type='application/json'
        )
        
        # Get code from cache
        verification_data = cache.get(f'email_verification:{self.email}')
        code = verification_data['code']
        
        # Verify
        response = self.client.post(
            self.url_verify,
            data=json.dumps({'email': self.email, 'code': code}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
    
    def test_verify_email_wrong_code(self):
        """Test verifying with wrong code"""
        # Send first
        self.client.post(
            self.url_send,
            data=json.dumps({'email': self.email}),
            content_type='application/json'
        )
        
        # Try wrong code
        response = self.client.post(
            self.url_verify,
            data=json.dumps({'email': self.email, 'code': '000000'}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('Invalid code', data['detail'])

class ExportTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.url_preview = '/api/exports/preview/'
        self.url_export = '/api/exports/'
        # Create test user
        from django.contrib.auth.models import User
        self.user = User.objects.create_user('testuser', 'test@example.com', 'password')
    
    def test_preview_export(self):
        """Test export preview"""
        response = self.client.post(
            self.url_preview,
            data=json.dumps({
                'format': 'csv',
                'data_type': 'elections',
                'time_range': 'all'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('preview', data)
    
    def test_export_requires_auth(self):
        """Test that export requires authentication"""
        response = self.client.post(
            self.url_export,
            data=json.dumps({'format': 'csv', 'data_type': 'elections'}),
            content_type='application/json'
        )
        
        # Should redirect to login or return 403
        self.assertIn(response.status_code, [302, 403])
    
    def test_export_with_auth(self):
        """Test export with authenticated user"""
        self.client.login(username='testuser', password='password')
        
        response = self.client.post(
            self.url_export,
            data=json.dumps({
                'format': 'csv',
                'data_type': 'elections',
                'time_range': 'all'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('download_url', data)
```

### Manual Testing

**Test Email Verification:**

```bash
# 1. Send verification email
curl -X POST http://localhost:8000/api/auth/send-verification/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -d '{"email":"test@example.com"}'

# 2. Get code from cache (in shell)
python manage.py shell
>>> from django.core.cache import cache
>>> cache.get('email_verification:test@example.com')

# 3. Verify with code
curl -X POST http://localhost:8000/api/auth/verify-email/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -d '{"email":"test@example.com","code":"123456"}'
```

**Test Export:**

```bash
# Preview export
curl -X POST http://localhost:8000/api/exports/preview/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -d '{"format":"csv","data_type":"elections","time_range":"all"}'

# Export data
curl -X POST http://localhost:8000/api/exports/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -d '{"format":"csv","data_type":"elections"}'
```

---

## Deployment

### Pre-Deployment Checklist

- [ ] Redis or cache backend installed and running
- [ ] Email credentials configured in settings.py
- [ ] CSRF_TRUSTED_ORIGINS updated with production domain
- [ ] HTTPS enabled (CSRF_COOKIE_SECURE = True)
- [ ] Email templates created
- [ ] Static files collected (`python manage.py collectstatic`)
- [ ] Unit tests passing
- [ ] Rate limits appropriately set for production load
- [ ] Database migrations run
- [ ] Error logging configured
- [ ] Monitoring/alerting set up

### Production Settings

```python
# settings.py for production

DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True

# Use Redis cache
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'CONNECTION_POOL_KWARGS': {'max_connections': 50}
        }
    }
}

# Email with SendGrid or similar
EMAIL_BACKEND = 'sendgrid_backend.SendgridBackend'
SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY')
DEFAULT_FROM_EMAIL = 'noreply@yourdomain.com'

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/var/log/evoting/django.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}
```

### Deployment Steps

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install openpyxl reportlab django-redis
   ```

2. **Set environment variables:**
   ```bash
   export REDIS_URL="redis://redis-server:6379/1"
   export EMAIL_HOST_PASSWORD="your-app-password"
   export SECRET_KEY="your-secret-key"
   ```

3. **Run migrations:**
   ```bash
   python manage.py migrate
   python manage.py createcachetable  # If using database cache
   ```

4. **Collect static files:**
   ```bash
   python manage.py collectstatic --noinput
   ```

5. **Start application:**
   ```bash
   gunicorn evoting_system.wsgi:application --bind 0.0.0.0:8000
   ```

6. **Start Redis (if not using other cache):**
   ```bash
   redis-server
   ```

---

## Troubleshooting

### Issue: "Cache backend not configured"

**Solution:** Add cache configuration to settings.py

### Issue: "Module 'openpyxl' not found"

**Solution:** `pip install openpyxl`

### Issue: "Email not being sent"

**Solution:**
- Check EMAIL_HOST and EMAIL_PORT
- Verify credentials (use app-specific password for Gmail)
- Check EMAIL_BACKEND setting
- Test with console backend first

### Issue: "CSRF verification failed"

**Solution:**
- Ensure CSRF token is extracted from cookies
- Pass token in X-CSRFToken header
- Check CSRF_COOKIE_SECURE setting for HTTPS
- Verify CSRF middleware is enabled

### Issue: "Rate limit exceeded"

**Solution:**
- Wait for time window to expire
- Adjust rate limits in api_views.py if needed
- Implement IP whitelisting for trusted sources

---

## Performance Optimization

### Cache Strategy

```python
# For frequently requested data
cache.set('election_results', data, 3600)  # 1 hour

# For user-specific data (shorter TTL)
cache.set(f'user_export:{user_id}', file, 300)  # 5 minutes
```

### Database Query Optimization

```python
# Use select_related for foreign keys
Election.objects.select_related('organizer').all()

# Use prefetch_related for many-to-many
Election.objects.prefetch_related('candidates').all()

# Use only() to limit fields
Election.objects.only('id', 'title', 'status')
```

### File Generation Optimization

- Stream large files instead of loading into memory
- Use pagination for large datasets
- Compress files before download
- Implement background task processing with Celery for very large exports

---

## Future Enhancements

1. **SMS verification** - Add phone-based OTP
2. **Two-factor authentication** - Email + security key
3. **Bulk export** - Export multiple data types
4. **Scheduled exports** - Automatic periodic exports
5. **Export templates** - Custom report templates
6. **Data encryption** - Encrypt sensitive exports
7. **Audit trail** - Log all export downloads
8. **API keys** - For programmatic access
9. **Webhook notifications** - Notify when export ready
10. **Compression** - Auto-compress large exports

---

## Support

For issues or questions:
- Check the troubleshooting section above
- Review test files for usage examples
- Check Django cache and email documentation
- Consult openpyxl and reportlab documentation for format-specific issues
