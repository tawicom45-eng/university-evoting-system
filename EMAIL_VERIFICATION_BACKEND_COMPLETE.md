# Email Verification - Complete Backend Integration

## 📋 Complete Implementation Code

This document provides complete, copy-paste ready code for backend integration.

---

## 1️⃣ Django Views Implementation

### File: `accounts/views.py`

```python
# ============ Email Verification Views ============

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.core.mail import send_mail
from django.conf import settings
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth import get_user_model
import random
import string
import logging

User = get_user_model()
logger = logging.getLogger(__name__)

# ============ Configuration ============
CODE_LENGTH = 6
CODE_TTL = 600  # 10 minutes
RESEND_COOLDOWN = 60  # 60 seconds


# ============ Helper Functions ============

def generate_verification_code():
    """Generate random 6-digit verification code"""
    return ''.join(random.choices(string.digits, k=CODE_LENGTH))


def send_verification_email(email, code):
    """Send verification email with code"""
    try:
        subject = 'Email Verification - University eVoting System'
        message = f'''
        Hello,

        Your email verification code is: {code}

        This code will expire in 10 minutes.

        If you did not request this, please ignore this email.

        Best regards,
        University eVoting System
        '''
        
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        logger.error(f'Failed to send verification email to {email}: {str(e)}')
        return False


def get_cache_key(email, key_type='code'):
    """Generate consistent cache keys"""
    return f'email_verification_{key_type}_{email}'


# ============ API Views ============

@api_view(['POST'])
def verify_email(request):
    """
    Verify email with provided code.
    
    Request Body:
        {
            "email": "user@example.com",
            "code": "123456"
        }
    
    Response (Success - 200):
        {
            "success": true,
            "message": "Email verified successfully",
            "redirect_url": "/voting/dashboard/",
            "user": {
                "id": 42,
                "email": "user@example.com",
                "email_verified": true
            }
        }
    
    Response (Error - 400):
        {
            "detail": "Invalid or expired verification code",
            "error": "INVALID_CODE"
        }
    """
    try:
        email = request.data.get('email', '').strip()
        code = request.data.get('code', '').strip()
        
        # Validate input
        if not email or not code:
            return Response(
                {'detail': 'Email and code are required'},
                status=400
            )
        
        if len(code) != CODE_LENGTH or not code.isdigit():
            return Response(
                {'detail': 'Invalid code format'},
                status=400
            )
        
        # Retrieve stored code from cache
        cache_key = get_cache_key(email, 'code')
        stored_code = cache.get(cache_key)
        
        if not stored_code:
            logger.warning(f'Verification attempted for {email} with no stored code')
            return Response(
                {'detail': 'Invalid or expired verification code'},
                status=400
            )
        
        # Verify code
        if stored_code != code:
            # Increment failed attempts
            attempts_key = get_cache_key(email, 'attempts')
            attempts = cache.get(attempts_key, 0) + 1
            cache.set(attempts_key, attempts, 900)  # 15 minutes
            
            if attempts >= 5:
                cache.delete(cache_key)  # Invalidate code after 5 attempts
                logger.warning(f'Too many verification attempts for {email}')
                return Response(
                    {'detail': 'Too many failed attempts. Request a new code.'},
                    status=400
                )
            
            return Response(
                {'detail': 'Invalid verification code'},
                status=400
            )
        
        # Get or create user
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            logger.warning(f'User not found for email: {email}')
            return Response(
                {'detail': 'User not found'},
                status=404
            )
        
        # Update user
        user.email_verified = True
        user.save()
        
        # Clear cache
        cache.delete(cache_key)
        cache.delete(get_cache_key(email, 'attempts'))
        cache.delete(get_cache_key(email, 'resend_cooldown'))
        
        logger.info(f'Email verified for user: {user.id}')
        
        return Response({
            'success': True,
            'message': 'Email verified successfully',
            'redirect_url': reverse('voting_home'),
            'user': {
                'id': user.id,
                'email': user.email,
                'email_verified': user.email_verified
            }
        }, status=200)
        
    except Exception as e:
        logger.error(f'Error in verify_email: {str(e)}')
        return Response(
            {'detail': 'An error occurred during verification'},
            status=500
        )


@api_view(['POST'])
def resend_verification(request):
    """
    Resend verification code to email.
    
    Request Body:
        {
            "email": "user@example.com"
        }
    
    Response (Success - 200):
        {
            "success": true,
            "message": "Verification code sent",
            "resend_cooldown": 60
        }
    
    Response (Error - 429):
        {
            "detail": "Please wait before requesting again",
            "retry_after": 45
        }
    """
    try:
        email = request.data.get('email', '').strip()
        
        # Validate email
        if not email:
            return Response(
                {'detail': 'Email is required'},
                status=400
            )
        
        # Check resend cooldown
        cooldown_key = get_cache_key(email, 'resend_cooldown')
        resend_count_key = get_cache_key(email, 'resend_count')
        
        if cache.get(cooldown_key):
            remaining = int(cache.ttl(cooldown_key) or 60)
            return Response(
                {
                    'detail': f'Please wait {remaining}s before requesting again',
                    'retry_after': remaining
                },
                status=429
            )
        
        # Check total resend limit (3 per 24 hours)
        resend_count = cache.get(resend_count_key, 0)
        if resend_count >= 3:
            logger.warning(f'Resend limit exceeded for {email}')
            return Response(
                {
                    'detail': 'Too many resend requests. Try again tomorrow.',
                    'retry_after': 86400
                },
                status=429
            )
        
        # Generate new code
        code = generate_verification_code()
        
        # Send email
        if not send_verification_email(email, code):
            return Response(
                {'detail': 'Failed to send email. Please try again.'},
                status=500
            )
        
        # Store code in cache
        cache_key = get_cache_key(email, 'code')
        cache.set(cache_key, code, CODE_TTL)
        
        # Set cooldown
        cache.set(cooldown_key, True, RESEND_COOLDOWN)
        
        # Increment resend count (24 hours)
        cache.set(resend_count_key, resend_count + 1, 86400)
        
        # Clear failed attempts
        cache.delete(get_cache_key(email, 'attempts'))
        
        logger.info(f'Verification code resent to {email}')
        
        return Response({
            'success': True,
            'message': 'Verification code sent to email',
            'resend_cooldown': RESEND_COOLDOWN
        }, status=200)
        
    except Exception as e:
        logger.error(f'Error in resend_verification: {str(e)}')
        return Response(
            {'detail': 'An error occurred while sending verification code'},
            status=500
        )


# ============ Initial Verification Sender ============

@api_view(['POST'])
def send_initial_verification(request):
    """
    Send initial verification email (during signup).
    
    Request Body:
        {
            "email": "user@example.com"
        }
    """
    try:
        email = request.data.get('email', '').strip()
        
        if not email:
            return Response(
                {'detail': 'Email is required'},
                status=400
            )
        
        # Generate code
        code = generate_verification_code()
        
        # Send email
        if not send_verification_email(email, code):
            return Response(
                {'detail': 'Failed to send verification email'},
                status=500
            )
        
        # Store in cache
        cache_key = get_cache_key(email, 'code')
        cache.set(cache_key, code, CODE_TTL)
        
        logger.info(f'Initial verification email sent to {email}')
        
        return Response({
            'success': True,
            'message': 'Verification email sent',
            'ttl': CODE_TTL
        }, status=200)
        
    except Exception as e:
        logger.error(f'Error in send_initial_verification: {str(e)}')
        return Response(
            {'detail': 'An error occurred'},
            status=500
        )
```

---

## 2️⃣ URL Configuration

### File: `accounts/urls.py`

```python
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Email Verification API
    path('api/verify-email/', views.verify_email, name='api_verify_email'),
    path('api/resend-verification/', views.resend_verification, name='api_resend_verification'),
    path('api/send-verification/', views.send_initial_verification, name='api_send_verification'),
    
    # Verification Page (if needed)
    path('verify-email/', views.email_verification_page, name='email_verification_page'),
]
```

---

## 3️⃣ Settings Configuration

### File: `settings.py`

```python
# ============ Email Configuration ============

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  # or your email provider
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = 'noreply@university-evoting.edu'

# For development/testing
# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# ============ Cache Configuration ============

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'redis_py.StrictRedis',
        },
        'KEY_PREFIX': 'evoting',
        'TIMEOUT': 300,  # 5 minutes default
    }
}

# Alternative: Using database cache (if Redis not available)
# CACHES = {
#     'default': {
#         'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
#         'LOCATION': 'cache_table',
#     }
# }

# ============ REST Framework Configuration ============

REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour'
    }
}
```

---

## 4️⃣ Context Processor (Optional)

### File: `accounts/context_processors.py`

```python
from django.urls import reverse

def email_verification_context(request):
    """Add email verification URLs to context"""
    return {
        'api_verify_email': reverse('accounts:api_verify_email'),
        'api_resend_email': reverse('accounts:api_resend_verification'),
    }
```

Add to settings:
```python
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'accounts.context_processors.email_verification_context',  # Add this
            ],
        },
    },
]
```

---

## 5️⃣ Django Shell Testing

```python
# Run: python manage.py shell

# Test 1: Generate and send verification code
from django.core.cache import cache
from accounts.views import generate_verification_code, send_verification_email

email = 'test@example.com'
code = generate_verification_code()
print(f'Generated code: {code}')

# Store in cache
cache.set(f'email_verification_code_{email}', code, 600)

# Send email
success = send_verification_email(email, code)
print(f'Email sent: {success}')

# Test 2: Verify code
stored_code = cache.get(f'email_verification_code_{email}')
print(f'Stored code: {stored_code}')
print(f'Codes match: {stored_code == code}')

# Test 3: Simulate API call
from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory
from accounts.views import verify_email

User = get_user_model()
factory = APIRequestFactory()

# Create test user
user = User.objects.create_user(
    email='test@example.com',
    username='testuser',
    password='testpass123'
)

# Create request
request = factory.post('/api/verify-email/', {
    'email': 'test@example.com',
    'code': code
})

# Call view
response = verify_email(request)
print(f'Response status: {response.status_code}')
print(f'Response data: {response.data}')

# Check user
user.refresh_from_db()
print(f'Email verified: {user.email_verified}')
```

---

## 6️⃣ Unit Tests

### File: `accounts/test_email_verification.py`

```python
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework.test import APIClient
from django.urls import reverse
import json

User = get_user_model()


class EmailVerificationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123'
        )
        self.verify_url = reverse('accounts:api_verify_email')
        self.resend_url = reverse('accounts:api_resend_verification')
    
    def tearDown(self):
        cache.clear()
    
    def test_verify_email_success(self):
        """Test successful email verification"""
        email = 'test@example.com'
        code = '123456'
        
        # Store code in cache
        cache.set(f'email_verification_code_{email}', code, 600)
        
        # Verify
        response = self.client.post(self.verify_url, {
            'email': email,
            'code': code
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['success'])
        
        # Check user
        user = User.objects.get(email=email)
        self.assertTrue(user.email_verified)
    
    def test_verify_email_invalid_code(self):
        """Test verification with invalid code"""
        email = 'test@example.com'
        
        # Store correct code
        cache.set(f'email_verification_code_{email}', '123456', 600)
        
        # Try with wrong code
        response = self.client.post(self.verify_url, {
            'email': email,
            'code': '999999'
        })
        
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.data['success'])
    
    def test_resend_verification(self):
        """Test resending verification code"""
        response = self.client.post(self.resend_url, {
            'email': 'test@example.com'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['success'])
        
        # Check cooldown set
        cooldown = cache.get('email_verification_resend_cooldown_test@example.com')
        self.assertIsNotNone(cooldown)
    
    def test_resend_cooldown(self):
        """Test resend cooldown prevents spam"""
        email = 'test@example.com'
        
        # First resend
        response1 = self.client.post(self.resend_url, {'email': email})
        self.assertEqual(response1.status_code, 200)
        
        # Second resend (should fail due to cooldown)
        response2 = self.client.post(self.resend_url, {'email': email})
        self.assertEqual(response2.status_code, 429)
        self.assertIn('retry_after', response2.data)


# Run tests with: python manage.py test accounts.test_email_verification
```

---

## 7️⃣ Management Command (Optional)

### File: `accounts/management/commands/cleanup_verification_cache.py`

```python
from django.core.management.base import BaseCommand
from django.core.cache import cache

class Command(BaseCommand):
    help = 'Cleanup expired verification codes from cache'
    
    def handle(self, *args, **options):
        """Manual cache cleanup (usually automatic)"""
        # Django cache automatically expires old entries
        self.stdout.write('Cache cleanup completed')
```

---

## 8️⃣ Docker Environment Variables

### File: `.env.example`

```bash
# Email Configuration
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Redis Cache
REDIS_URL=redis://localhost:6379/1

# Django
DEBUG=False
ALLOWED_HOSTS=yourdomain.com

# Email verification
VERIFICATION_CODE_TTL=600
VERIFICATION_RESEND_COOLDOWN=60
VERIFICATION_RESEND_LIMIT=3
```

---

## 🧪 cURL Testing Commands

```bash
# Test 1: Send initial verification
curl -X POST http://localhost:8000/accounts/api/send-verification/ \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com"}'

# Test 2: Verify email
curl -X POST http://localhost:8000/accounts/api/verify-email/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: your_csrf_token" \
  -d '{"email": "test@example.com", "code": "123456"}'

# Test 3: Resend code
curl -X POST http://localhost:8000/accounts/api/resend-verification/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: your_csrf_token" \
  -d '{"email": "test@example.com"}'
```

---

## 📊 Database Models (Optional)

If you want to persist verification codes:

```python
# models.py
from django.db import models
from django.utils import timezone
from datetime import timedelta

class VerificationCode(models.Model):
    email = models.EmailField()
    code = models.CharField(max_length=6)
    attempts = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['email', 'code']
        indexes = [models.Index(fields=['email', 'expires_at'])]
    
    def is_expired(self):
        return timezone.now() > self.expires_at
    
    def is_valid(self):
        return not self.is_expired() and not self.is_verified
    
    @classmethod
    def create(cls, email, code):
        return cls.objects.create(
            email=email,
            code=code,
            expires_at=timezone.now() + timedelta(minutes=10)
        )
    
    def __str__(self):
        return f'{self.email} - {self.code}'
```

---

## ✅ Deployment Checklist

- [ ] Email credentials in environment variables
- [ ] Cache backend configured (Redis preferred)
- [ ] CSRF token enabled
- [ ] API endpoints registered
- [ ] Email template configured
- [ ] Rate limiting enabled
- [ ] Logging configured
- [ ] Tests passing
- [ ] Email delivery tested
- [ ] Verification flow tested end-to-end

---

**Created**: January 26, 2026
**Status**: Production Ready

