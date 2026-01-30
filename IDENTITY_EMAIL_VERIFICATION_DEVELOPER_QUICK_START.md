# Identity Email Verification - Developer Quick Start

## 30-Second Overview

The system sends a one-click verification email to users who need to verify identity (e.g., IP appeal). The email contains a secure token that auto-submits when clicked, no manual code entry needed.

```
User → Send Email → Click Link → Auto-Submit → ✅ Success
```

## Routes Cheat Sheet

```
GET  /accounts/verify-identity/
     └─ Show verification method selection (email, phone, etc.)

POST /api/auth/send-verification/
     ├─ Generate token
     ├─ Save to DB
     └─ Send email with auto-post link

GET  /accounts/verify-identity/email/post/?email=X&token=Y
     └─ Show loading page that auto-submits

POST /accounts/email/verify/post/consume/
     ├─ Validate token
     ├─ Mark token used
     └─ Show success page

GET  /accounts/verify-identity/complete/
     └─ Show success page (can redirect here instead of POST)
```

## Key Files to Know

| File | Purpose | Key Function |
|------|---------|--------------|
| `template_views.py` | Backend logic | `identity_verify_auto_post()`, `email_verify_post_consume()`, `identity_verification_complete()` |
| `template_urls.py` | URL routing | Maps paths to view functions |
| `verify_identity.html` | Method selection | Email/phone/questions/ID selection |
| `identity_verify_auto_post.html` | Loading page | Shows spinner, auto-submits form |
| `identity_verification_complete.html` | Success page | Green checkmark, next steps |
| `api_views.py` | Email sending | `send_verification_email()` generates token & sends |
| `models_voting.py` | Database model | `EmailVerificationToken` stores tokens |

## Code Examples

### Generate & Send Verification Email

```python
# In api_views.py - send_verification_email()
from accounts.models_voting import EmailVerificationToken
import secrets

def send_verification_email(request, email):
    # Generate secure token
    token = secrets.token_urlsafe(32)  # 43 characters
    
    # Save to DB
    token_obj = EmailVerificationToken.objects.create(
        email=email,
        token=token,
        used=False,
        metadata={
            'email_ip': request.META.get('REMOTE_ADDR'),
            'user_agent': request.META.get('HTTP_USER_AGENT'),
        }
    )
    
    # Generate auto-post link
    verification_link = f"https://evoting.university.ac.ke/accounts/verify-identity/email/post/?email={email}&token={token}"
    
    # Send email (see email template below)
    send_mail(
        subject='Email Verification Required',
        message=f'Click to verify: {verification_link}',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
    )
    
    return {'status': 'success', 'message': 'Email sent'}
```

### Render Auto-Post Landing Page

```python
# In template_views.py
def identity_verify_auto_post(request):
    """Render page that auto-submits form after 1.5s"""
    email = request.GET.get('email', '')
    token = request.GET.get('token', '')
    
    return render(request, 'accounts/identity_verify_auto_post.html', {
        'email': email,
        'token': token,
    })
```

### Consume Token (Validate & Mark Used)

```python
# In template_views.py
def email_verify_post_consume(request):
    """Validate token, mark used, show success"""
    if request.method != 'POST':
        return redirect('accounts:verify-identity')
    
    email = request.POST.get('email')
    token = request.POST.get('token')
    
    # Lookup token in DB
    token_obj = EmailVerificationToken.objects.filter(
        email__iexact=email,
        token=token,
        used=False  # Must not be used already
    ).first()
    
    if not token_obj:
        return render(request, 'accounts/verification_required.html', {
            'error': 'Invalid or expired token'
        })
    
    # Check expiry (must be within 24 hours)
    if not token_obj.is_valid():  # Checks expiry time
        return render(request, 'accounts/verification_required.html', {
            'error': 'Token expired (24 hour limit)'
        })
    
    # Mark as used
    token_obj.used = True
    token_obj.metadata['used_at'] = timezone.now().isoformat()
    token_obj.save()
    
    # Cache verification status
    cache.set(f'email_verified:{email}', {
        'verified_at': timezone.now().isoformat(),
        'method': 'email_link',
    }, 86400)  # 24 hours
    
    # Show success page
    return render(request, 'accounts/identity_verification_complete.html', {
        'email': email
    })
```

### Email Template

```html
<!-- accounts/email_templates/verify_identity_email.html -->
<h2>Email Verification Required</h2>

<p>Your verification code: <strong>482951</strong></p>

<p>Or click the link below to verify immediately:</p>

<p>
    <a href="{{ verification_link }}" 
       style="background: #00b359; color: white; padding: 12px 24px; 
              text-decoration: none; border-radius: 4px; display: inline-block;">
        ✓ Verify Email
    </a>
</p>

<p>
    <small>
        This link expires in 24 hours.<br>
        Valid for one-time use only.<br>
        If you didn't request this, please ignore.
    </small>
</p>
```

### Auto-Post Form (JavaScript)

```html
<!-- In identity_verify_auto_post.html -->
<form id="verificationForm" method="POST" 
      action="{% url 'email-verify-post-consume' %}">
    {% csrf_token %}
    <input type="hidden" name="email" value="{{ email }}">
    <input type="hidden" name="token" value="{{ token }}">
</form>

<script>
document.addEventListener('DOMContentLoaded', function() {
    // Wait 1.5 seconds, then auto-submit
    setTimeout(() => {
        document.getElementById('verificationForm').submit();
    }, 1500);
});
</script>
```

## Testing Guide

### Test Happy Path

```bash
# 1. Send verification email
curl -X POST http://localhost:8000/api/auth/send-verification/ \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com"}'

# Check email for link
# 2. Visit auto-post link
curl http://localhost:8000/accounts/verify-identity/email/post/?email=test@example.com&token=TOKEN_HERE

# Should see loading page, then auto-POST happens
# 3. Check database
python manage.py dbshell
  SELECT * FROM accounts_emailverificationtoken WHERE email='test@example.com';
  # Should see used=True after auto-post
```

### Test Edge Cases

```python
# Test 1: Expired token (> 24 hours)
token = EmailVerificationToken.objects.create(
    email='test@example.com',
    token='test_token',
    created_at=timezone.now() - timedelta(hours=25)
)
# Should show "Token expired" error

# Test 2: Already used token
token = EmailVerificationToken.objects.create(
    email='test@example.com',
    token='test_token',
    used=True
)
# Should show "Invalid token" error

# Test 3: Wrong email/token combo
# Should show "Invalid token" error

# Test 4: Missing parameters
# Should show "Missing verification parameters" error
```

### Debug Database State

```sql
-- See all verification tokens
SELECT 
    id, 
    email, 
    token, 
    used, 
    created_at, 
    expires_at,
    metadata
FROM accounts_emailverificationtoken
ORDER BY created_at DESC;

-- See only unused tokens
SELECT * FROM accounts_emailverificationtoken 
WHERE used = False AND expires_at > NOW();

-- See recently consumed tokens
SELECT * FROM accounts_emailverificationtoken 
WHERE used = True 
ORDER BY created_at DESC LIMIT 10;

-- Check expiry calculation
SELECT 
    email,
    created_at,
    expires_at,
    (expires_at - NOW()) as time_remaining,
    used
FROM accounts_emailverificationtoken;
```

### Monitor Cache

```python
# Check cached verification status
from django.core.cache import cache

email = 'test@example.com'
status = cache.get(f'email_verified:{email}')
print(status)  # Should show: {'verified_at': '...', 'method': '...'}

# Check pending verification code
pending = cache.get(f'email_verification:{email}')
print(pending)  # Should show: {'code': 'OTP', 'token': 'TOKEN', ...}
```

## Common Pitfalls

| Issue | Cause | Fix |
|-------|-------|-----|
| Token not found | Email/token mismatch | Ensure URL params match exactly |
| "Token already used" | Clicking link twice | Token marked used after first click |
| Auto-post not working | JavaScript disabled | Provide manual submit button fallback |
| Email not sent | SMTP not configured | Check EMAIL_* settings in settings.py |
| Expired token | > 24 hours old | User must request new email |
| CSRF validation failed | Missing CSRF token | Ensure form includes {% csrf_token %} |

## Configuration Checklist

```python
# settings.py must have:

# Email sending
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.getenv('EMAIL_HOST')
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = 'noreply@evoting.university.ac.ke'

# Cache for token storage
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}

# Middleware
MIDDLEWARE = [
    # ... 
    'accounts.middleware.GeoBlockingMiddleware',
]

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        # ... connection details ...
    }
}
```

## URL Configuration

```python
# accounts/template_urls.py

urlpatterns = [
    # Verification flow
    path('verify-identity/', VerifyIdentityPageView.as_view(), name='verify-identity'),
    path('verify-identity/email/post/', identity_verify_auto_post, name='identity-verify-email-post'),
    path('verify-identity/complete/', identity_verification_complete, name='identity-verify-complete'),
    path('email/verify/post/consume/', email_verify_post_consume, name='email-verify-post-consume'),
    
    # ... other routes ...
]

# accounts/api_urls.py or similar
urlpatterns = [
    path('auth/send-verification/', send_verification_email, name='send-verification'),
    # ... other API routes ...
]
```

## Production Deployment

```bash
# 1. Ensure models are migrated
python manage.py migrate accounts

# 2. Test email sending
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Test', 'Test message', 'from@example.com', ['to@example.com'])

# 3. Verify cache is running
redis-cli ping  # Should return PONG

# 4. Check geolocation middleware is enabled
# Verify in settings.py MIDDLEWARE list

# 5. Test complete flow in staging
# See "Testing Guide" section above

# 6. Monitor in production
# Track:
# - Email send success rate
# - Token consumption success rate
# - Average time to verification
# - Failed token validations
```

## Troubleshooting

**Problem:** Email not received
```python
# Check SMTP settings
python manage.py shell
>>> from django.core.mail import get_connection
>>> conn = get_connection()
>>> conn.open()  # Should not raise error
>>> conn.close()

# Check email logs
# tail -f logs/email.log
```

**Problem:** Token not found after clicking link
```python
# Check URL was not altered
# Verify email and token are URL-encoded properly
# Check database has the token
python manage.py shell
>>> from accounts.models_voting import EmailVerificationToken
>>> EmailVerificationToken.objects.filter(email='test@example.com').exists()
```

**Problem:** Auto-submit not working
```javascript
// Add manual fallback button to identity_verify_auto_post.html
<button onclick="document.getElementById('verificationForm').submit()">
    Click here if not redirected
</button>
```

## Performance Tips

1. **Cache tokens in Redis** - Faster than DB lookup
2. **Index used field** - Queries filter on `used=False`
3. **Index email field** - Queries filter on `email`
4. **Batch delete expired tokens** - Scheduled task to clean up
5. **Monitor email queue** - Use Celery for async sending

## Security Reminders

✅ Always use HTTPS for token URLs
✅ Never log the full token
✅ Limit token lifetime to 24 hours
✅ Mark token used immediately after consumption
✅ Implement rate limiting on API endpoint
✅ Include CSRF token in all forms
✅ Validate email format before sending
✅ Monitor for brute force token guessing

## Related Resources

- [Django Email Documentation](https://docs.djangoproject.com/en/4.2/topics/email/)
- [Django Caching Documentation](https://docs.djangoproject.com/en/4.2/topics/cache/)
- [Python secrets Module](https://docs.python.org/3/library/secrets.html)
- [IP Blocking System](./IP_BLOCKING_SYSTEM.md)
- [Complete Flow Diagrams](./IDENTITY_EMAIL_VERIFICATION_FLOW_DIAGRAMS.md)
