# Email Verification & Export API - Quick Reference

## 5-Minute Setup

### Step 1: Copy Files
```bash
# Copy API views to accounts app
cp /path/to/api_views.py university_evoting/accounts/

# Create api_urls.py in accounts app
# (Already created via api_urls.py file)
```

### Step 2: Update Main URLs
Edit `university_evoting/evoting_system/urls.py`:

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('accounts.api_urls')),  # Add this line
]
```

### Step 3: Configure Cache
Edit `university_evoting/evoting_system/settings.py`:

```python
# For Redis (recommended)
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}

# Or database cache
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'cache_table',
    }
}
```

### Step 4: Configure Email
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'app-specific-password'
DEFAULT_FROM_EMAIL = 'noreply@evoting.edu'
```

### Step 5: Create Email Template
Create: `accounts/templates/accounts/email_verification_email.html`

[See BACKEND_IMPLEMENTATION_GUIDE_V2.md for template code]

### Step 6: Install Packages
```bash
pip install openpyxl reportlab django-redis
python manage.py createcachetable  # If using db cache
```

---

## API Endpoints Summary

### Email Verification

| Endpoint | Method | Rate Limit | Purpose |
|----------|--------|-----------|---------|
| `/api/auth/send-verification/` | POST | 5/min | Send OTP code |
| `/api/auth/verify-email/` | POST | 5/min | Verify code |
| `/api/auth/resend-verification/` | POST | 3/min | Resend code |

### Export

| Endpoint | Method | Rate Limit | Purpose |
|----------|--------|-----------|---------|
| `/api/exports/preview/` | POST | 10/min | Preview data |
| `/api/exports/` | POST | 5/min | Generate export |
| `/api/exports/download/<filename>/` | GET | ∞ | Download file |

---

## Request/Response Examples

### 1. Send Verification Email

**Request:**
```bash
curl -X POST http://localhost:8000/api/auth/send-verification/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -d '{"email":"user@example.com"}'
```

**Response:**
```json
{
    "success": true,
    "message": "Verification code sent to your email",
    "email": "user@example.com",
    "expires_in": 600
}
```

---

### 2. Verify Email Code

**Request:**
```bash
curl -X POST http://localhost:8000/api/auth/verify-email/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -d '{"email":"user@example.com","code":"123456"}'
```

**Response:**
```json
{
    "success": true,
    "message": "Email verified successfully",
    "redirect_url": "/elections/",
    "verified_at": "2026-01-26T10:30:45.123456Z"
}
```

---

### 3. Resend Verification Code

**Request:**
```bash
curl -X POST http://localhost:8000/api/auth/resend-verification/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -d '{"email":"user@example.com"}'
```

**Response:**
```json
{
    "success": true,
    "message": "New verification code sent to your email",
    "expires_in": 600
}
```

---

### 4. Preview Export

**Request:**
```bash
curl -X POST http://localhost:8000/api/exports/preview/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -d '{
    "format":"csv",
    "data_type":"elections",
    "time_range":"all",
    "include_headers":true
  }'
```

**Response:**
```json
{
    "success": true,
    "preview": "id,title,status,started,voters,votes_cast,participation...",
    "rows_count": 10,
    "data_type": "elections",
    "format": "csv"
}
```

---

### 5. Export Data

**Request:**
```bash
curl -X POST http://localhost:8000/api/exports/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -d '{
    "format":"csv",
    "data_type":"elections",
    "time_range":"month",
    "include_headers":true,
    "include_metadata":true
  }'
```

**Response:**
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

---

### 6. Download Export File

**Request:**
```bash
curl -X GET http://localhost:8000/api/exports/download/export_elections_20260126_103045.csv/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
- Binary file content with appropriate headers
- Content-Disposition: attachment; filename="export_elections_..."

---

## Frontend Integration Examples

### Using JavaScript Fetch API

```javascript
// Get CSRF token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

const CSRF_TOKEN = getCookie('csrftoken');

// Send verification email
async function sendVerificationEmail(email) {
    const response = await fetch('/api/auth/send-verification/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': CSRF_TOKEN
        },
        credentials: 'same-origin',
        body: JSON.stringify({ email: email })
    });
    
    return await response.json();
}

// Verify email code
async function verifyEmail(email, code) {
    const response = await fetch('/api/auth/verify-email/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': CSRF_TOKEN
        },
        credentials: 'same-origin',
        body: JSON.stringify({ email: email, code: code })
    });
    
    return await response.json();
}

// Export data
async function exportData(format, dataType) {
    const response = await fetch('/api/exports/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': CSRF_TOKEN
        },
        credentials: 'same-origin',
        body: JSON.stringify({
            format: format,
            data_type: dataType,
            time_range: 'all',
            include_headers: true
        })
    });
    
    const data = await response.json();
    
    // Download file
    if (data.success) {
        const link = document.createElement('a');
        link.href = data.download_url;
        link.download = data.filename;
        link.click();
    }
    
    return data;
}
```

---

## Error Codes Reference

### Success Codes
- `200` - Success
- `201` - Created

### Client Errors
- `400` - Bad request (invalid email, code format, etc.)
- `401` - Unauthorized (not logged in)
- `403` - Forbidden (no permission)
- `404` - Not found (file expired)
- `410` - Gone (code expired)
- `429` - Too many requests (rate limited)

### Server Errors
- `500` - Internal server error
- `503` - Service unavailable

---

## Common Issues & Solutions

### Issue: "CSRF verification failed"
**Solution:** Ensure X-CSRFToken header is set with token from cookie

### Issue: "Email not sent"
**Solution:** Check EMAIL_HOST, EMAIL_PORT, and EMAIL_HOST_PASSWORD in settings

### Issue: "Cache connection refused"
**Solution:** Verify Redis is running: `redis-cli ping` should return PONG

### Issue: "Rate limit exceeded"
**Solution:** Wait for time window to expire (typically 60-120 seconds)

### Issue: "Module not found" (openpyxl, reportlab)
**Solution:** `pip install openpyxl reportlab`

---

## Testing Commands

```bash
# Test email verification
python manage.py shell
>>> from django.core.cache import cache
>>> from accounts.api_views import send_verification_email
>>> # Cache will contain generated code

# Run unit tests
python manage.py test accounts.tests.test_api

# Load test
# Use Apache Bench or wrk:
ab -n 100 -c 10 -p payload.json http://localhost:8000/api/exports/preview/
```

---

## Security Checklist

- [ ] CSRF token validation enabled
- [ ] HTTPS enforced (CSRF_COOKIE_SECURE = True)
- [ ] Rate limiting configured
- [ ] Authentication required for sensitive endpoints
- [ ] Input validation on all endpoints
- [ ] Error messages don't leak sensitive info
- [ ] Cache entries have appropriate TTL
- [ ] Database passwords in environment variables
- [ ] Email credentials in environment variables
- [ ] Logging configured for errors only
- [ ] SQL injection prevention (using ORM)
- [ ] XSS prevention (escape output)

---

## Performance Tips

1. **Cache results:**
   ```python
   cache.set('elections_data', data, 3600)
   ```

2. **Limit query results:**
   ```python
   Election.objects.all()[:100]
   ```

3. **Use database indexes:**
   ```python
   class Election(models.Model):
       created_at = models.DateTimeField(db_index=True)
   ```

4. **Stream large files:**
   ```python
   response = StreamingHttpResponse(file_iterator)
   ```

5. **Use pagination:**
   ```python
   from django.core.paginator import Paginator
   paginator = Paginator(queryset, 100)
   ```

---

## Environment Variables

```bash
# Cache
REDIS_URL=redis://localhost:6379/1

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=app-specific-password
DEFAULT_FROM_EMAIL=noreply@evoting.edu

# Security
SECRET_KEY=your-secret-key-here
DEBUG=False

# Database
DATABASE_URL=postgresql://user:password@localhost/dbname
```

---

## Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django Cache Framework](https://docs.djangoproject.com/en/4.0/topics/cache/)
- [Django Email](https://docs.djangoproject.com/en/4.0/topics/email/)
- [openpyxl](https://openpyxl.readthedocs.io/)
- [reportlab](https://www.reportlab.com/docs/reportlab-userguide.pdf)
- [CSRF Protection](https://docs.djangoproject.com/en/4.0/middleware/csrf/)

---

## Quick Deployment

```bash
# 1. Install dependencies
pip install -r requirements.txt openpyxl reportlab django-redis

# 2. Update settings
# - Add CACHES configuration
# - Add EMAIL_* settings
# - Update ALLOWED_HOSTS

# 3. Copy API files
cp api_views.py accounts/
cp api_urls.py accounts/

# 4. Update main URLs
# - Add path('api/', include('accounts.api_urls'))

# 5. Run migrations
python manage.py migrate
python manage.py createcachetable

# 6. Collect static files
python manage.py collectstatic --noinput

# 7. Start server
gunicorn evoting_system.wsgi:application --bind 0.0.0.0:8000

# 8. In separate terminal, start Redis
redis-server
```

---

**Created:** January 26, 2026
**Version:** 1.0
**Status:** Production Ready
