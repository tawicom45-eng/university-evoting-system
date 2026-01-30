# Third Party Auth - Quick Setup Guide

## 🚀 Installation Steps

### Step 1: Add URLs to Django Project

Edit `university_evoting/urls.py` and add:

```python
from django.urls import path, include
from accounts.third_party_auth import (
    ThirdPartyAuthView,
    auth_stats,
    test_provider,
    log_auth_event,
    analytics_log,
    authenticate_provider
)

urlpatterns = [
    # ... existing urls ...
    
    # Third-party authentication
    path('accounts/third-party-auth/', ThirdPartyAuthView.as_view(), name='third-party-auth'),
    
    # API endpoints for third-party auth
    path('api/accounts/auth/stats/', auth_stats, name='auth-stats'),
    path('api/accounts/auth/test-provider/', test_provider, name='test-provider'),
    path('api/accounts/auth/log-event/', log_auth_event, name='log-auth-event'),
    path('api/accounts/analytics/log/', analytics_log, name='analytics-log'),
    
    # Provider authentication endpoints
    path('accounts/authenticate/<str:provider_id>/', authenticate_provider, name='authenticate-provider'),
]
```

### Step 2: Update Django Settings

Add to `settings.py`:

```python
# Third Party Authentication Configuration
THIRD_PARTY_AUTH = {
    'PROVIDERS': {
        'google': {
            'CLIENT_ID': 'your-google-client-id.apps.googleusercontent.com',
            'CLIENT_SECRET': 'your-google-client-secret',
            'CALLBACK_URL': 'https://yourdomain.edu/accounts/callback/google/'
        },
        'microsoft': {
            'CLIENT_ID': 'your-microsoft-client-id',
            'CLIENT_SECRET': 'your-microsoft-client-secret',
            'TENANT': 'common',
            'CALLBACK_URL': 'https://yourdomain.edu/accounts/callback/microsoft/'
        },
        'github': {
            'CLIENT_ID': 'your-github-client-id',
            'CLIENT_SECRET': 'your-github-client-secret',
            'CALLBACK_URL': 'https://yourdomain.edu/accounts/callback/github/'
        },
        'okta': {
            'DOMAIN': 'your-domain.okta.com',
            'CLIENT_ID': 'your-okta-client-id',
            'CLIENT_SECRET': 'your-okta-client-secret',
            'CALLBACK_URL': 'https://yourdomain.edu/accounts/callback/okta/'
        },
        'saml': {
            'ENTITY_ID': 'https://yourdomain.edu/saml/metadata/',
            'CERTIFICATE_PATH': '/path/to/saml-cert.pem',
            'PRIVATE_KEY_PATH': '/path/to/saml-key.pem',
            'IDP_SSO_URL': 'https://idp.example.com/sso'
        }
    }
}

# Analytics logging
ANALYTICS_ENABLED = True
ANALYTICS_LOG_LEVEL = 'INFO'
```

### Step 3: Verify Files

Check that these files exist:

```bash
# Frontend
ls -la university_evoting/templates/accounts/third_party_auth.html
ls -la university_evoting/templates/accounts/login.html
ls -la university_evoting/templates/accounts/sso_integration.html

# Backend
ls -la university_evoting/accounts/third_party_auth.py

# Documentation
ls -la THIRD_PARTY_AUTH_INTEGRATION_GUIDE.md
ls -la THIRD_PARTY_AUTH_QUICK_SETUP.md
```

### Step 4: Run Tests

```bash
python manage.py runserver

# Navigate to:
# http://localhost:8000/accounts/third-party-auth/
# http://localhost:8000/accounts/login/
# http://localhost:8000/accounts/sso-integration/
```

## ✅ Verification Checklist

- [ ] Navigate to `/accounts/third-party-auth/` - Page loads successfully
- [ ] All 5 provider cards display with icons and descriptions
- [ ] Breadcrumb navigation shows: Home > SSO > Third Party Authentication
- [ ] Statistics display: 5 Available Providers, 5 Active, High Security
- [ ] Test button works for each provider
- [ ] Sign In button redirects to authentication page
- [ ] Link in login page works: "View all authentication options"
- [ ] Link in SSO integration page works: "View all authentication options"
- [ ] Notifications appear when testing/authenticating
- [ ] Browser console shows no errors
- [ ] Mobile layout is responsive
- [ ] All animations are smooth

## 🔗 Navigation Links

### From Login Page
```
Login Page → "View all authentication options" → Third Party Auth
```

### From SSO Integration Page
```
SSO Integration → "View all authentication options" → Third Party Auth
```

### Direct Access
```
http://yourdomain.edu/accounts/third-party-auth/
```

## 📊 API Endpoints Reference

### Get Statistics
```bash
curl -X GET http://localhost:8000/api/accounts/auth/stats/
```

### Test Provider
```bash
curl -X POST http://localhost:8000/api/accounts/auth/test-provider/ \
  -H "Content-Type: application/json" \
  -d '{"provider": "google"}'
```

### Log Authentication Event
```bash
curl -X POST http://localhost:8000/api/accounts/auth/log-event/ \
  -H "Content-Type: application/json" \
  -d '{"action": "auth_initiated", "provider": "google"}'
```

### Log Analytics
```bash
curl -X POST http://localhost:8000/api/accounts/analytics/log/ \
  -H "Content-Type: application/json" \
  -d '{"action": "page_load", "page": "third_party_auth"}'
```

## 🎨 Customization

### Change Colors
Edit `third_party_auth.html` `:root` CSS variables:

```css
:root {
    --primary-green: #00b359;      /* Main green */
    --secondary-green: #009d4d;    /* Darker green */
    --dark-green: #007a3d;         /* Very dark green */
    --light-green: #e6f7f0;        /* Light background */
    --very-light-green: #f0faf6;   /* Lighter background */
}
```

### Add New Provider
1. Add to `PROVIDERS` dict in `third_party_auth.py`
2. Update `providers-grid` in HTML with new card
3. Update JavaScript controller `providers` state object

### Change Animations
Edit `@keyframes` in `<style>` block

### Modify Notification Duration
Edit `setTimeout` in `showNotification()` method (default: 4000ms)

## 🔒 Security Best Practices

1. ✅ Keep CSRF token validation enabled
2. ✅ Use HTTPS in production
3. ✅ Store credentials in environment variables
4. ✅ Validate all provider responses
5. ✅ Sanitize user data before storing
6. ✅ Log all authentication attempts
7. ✅ Implement rate limiting on auth endpoints
8. ✅ Use secure cookie flags

## 📝 Environment Variables

Create `.env` file:

```bash
# Google OAuth
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret

# Microsoft Azure
MICROSOFT_CLIENT_ID=your-client-id
MICROSOFT_CLIENT_SECRET=your-client-secret
MICROSOFT_TENANT=common

# GitHub
GITHUB_CLIENT_ID=your-client-id
GITHUB_CLIENT_SECRET=your-client-secret

# Okta
OKTA_DOMAIN=your-domain.okta.com
OKTA_CLIENT_ID=your-client-id
OKTA_CLIENT_SECRET=your-client-secret

# SAML
SAML_ENTITY_ID=https://yourdomain.edu/saml/metadata/
SAML_CERTIFICATE_PATH=/path/to/cert.pem
SAML_PRIVATE_KEY_PATH=/path/to/key.pem
```

Load in Django settings:

```python
import os
from dotenv import load_dotenv

load_dotenv()

THIRD_PARTY_AUTH = {
    'PROVIDERS': {
        'google': {
            'CLIENT_ID': os.getenv('GOOGLE_CLIENT_ID'),
            'CLIENT_SECRET': os.getenv('GOOGLE_CLIENT_SECRET'),
        },
        # ... etc
    }
}
```

## 📱 Responsive Design

### Breakpoints
- Desktop (1024px+): Full grid, 3 columns
- Tablet (768px-1024px): 2-3 column grid, adjusted spacing
- Mobile (<768px): Single column, full width

Test on devices:
```bash
# Chrome DevTools: Ctrl+Shift+M
# Firefox DevTools: Ctrl+Shift+K → Responsive Design Mode
```

## 🐛 Troubleshooting

### Pages Not Found (404)
Solution: Check URL configuration in `urls.py`

### API Endpoints Not Responding
Solution: Verify endpoints are included in `urls.py`

### Notifications Not Appearing
Solution: Check if `notificationContainer` div exists in HTML

### CSRF Token Error
Solution: Ensure cookies are enabled and token is in form or headers

### Styling Looks Off
Solution: Clear browser cache (Ctrl+Shift+Delete)

## 📞 Support

For issues:
1. Check browser console for JavaScript errors
2. Check Django logs for backend errors
3. Review THIRD_PARTY_AUTH_INTEGRATION_GUIDE.md
4. Contact support@university.edu

## 🎓 Related Documentation

- [Integration Guide](THIRD_PARTY_AUTH_INTEGRATION_GUIDE.md)
- [Backend Implementation](BACKEND_IMPLEMENTATION_GUIDE_V2.md)
- [SSO Integration](CALENDAR_INTEGRATION_COMPLETE.md)
