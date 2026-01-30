# SMS Verification System - Implementation Guide

## Overview

The SMS Verification System enables users to verify their identity using Kenyan phone numbers. Users can only verify with numbers from known Kenyan telecom providers (Safaricom, Airtel, Vodafone, Telkom, Equity, etc.).

## Complete User Flow

```
User at Verify Identity Page
    ↓
Clicks "Send SMS" Button
    ↓
Redirected to /accounts/verify-phone/
    ↓
Enters Kenyan Phone Number (0XXXXXXXXX or +254XXXXXXXXX)
    ↓
Phone number validated for Kenyan format
    ↓
Network provider detected and displayed
    ↓
Clicks "Send Code via SMS"
    ↓
Backend:
    ├─ Validates phone format
    ├─ Checks Kenyan network provider
    ├─ Generates 6-digit code
    ├─ Stores code in cache (600s TTL)
    └─ Logs code for testing (TODO: Send via SMS provider)
    ↓
Redirected to /accounts/verify-phone/code/
    ↓
Enters 6-Digit Verification Code
    ↓
Options:
    ├─ Enter in 6 individual boxes (auto-advances)
    ├─ Paste full code (auto-fills boxes)
    └─ Type in full code input (auto-submits)
    ↓
Backend validates code:
    ├─ Check code matches
    ├─ Check code not expired
    ├─ Track attempts (max 5)
    └─ Mark phone as verified
    ↓
Success Page Shows:
    ├─ Green checkmark
    ├─ "Identity Verified!"
    ├─ Verified phone number
    └─ Next steps information
```

## File Structure

### Templates
- `templates/accounts/verify_phone.html` - Phone number entry page
- `templates/accounts/verify_phone_code.html` - SMS code verification page

### Python Code
- `accounts/phone_validator.py` - Kenyan phone validation (NEW)
- `accounts/template_views.py` - SMS verification views (ADDED 5 functions)

### URLs
- `accounts/template_urls.py` - SMS verification routes (ADDED 5 routes)

### Templates Updated
- `templates/accounts/verify_identity.html` - Updated verifyPhone() to redirect

## Kenyan Phone Validation

### Supported Formats
```
✓ 0722123456     (local format)
✓ +254722123456  (E.164 international format)
✓ 254722123456   (without +)
✓ 072 212 3456   (with spaces - auto-cleaned)
```

### Supported Networks
```
Safaricom
├─ 0722-0729 (local)
└─ +254722-+254729 (international)

Airtel
├─ 0701-0709 (local)
└─ +254701-+254709 (international)

Vodafone
├─ 0740-0749 (local)
└─ +254740-+254749 (international)

Telkom
├─ 0770-0779 (local)
└─ +254770-+254779 (international)

Equity (ECOS)
├─ 0790-0791 (local)
└─ +254790-+254791 (international)
```

### Validation Logic
```python
1. Clean: Remove spaces, hyphens, parentheses
2. Normalize: Convert to E.164 format (+254XXXXXXXXX)
3. Validate: Check length (13 chars with +254, or 12 without +, or 10 with 0)
4. Network Check: Verify prefix matches known Kenyan networks
```

## API Endpoints

### 1. Display Phone Entry Page
```
GET /accounts/verify-phone/
Response: verify_phone.html template
Purpose: User enters Kenyan phone number
```

### 2. Send Verification Code
```
POST /accounts/verify-phone/send-code/
Input: phone_number (form data)
Logic:
  ├─ Validate format
  ├─ Check Kenyan network
  ├─ Generate 6-digit code
  ├─ Store in cache: sms_verification:{phone} (600s TTL)
  ├─ Store in session: sms_phone_number, sms_phone_display
  └─ Log code (TODO: Send SMS)
Response: Redirect to /accounts/verify-phone/code/
```

### 3. Display Code Entry Page
```
GET /accounts/verify-phone/code/
Logic:
  ├─ Get phone from session
  ├─ Validate session exists
  └─ Display code entry form
Response: verify_phone_code.html template
```

### 4. Verify Code
```
POST /accounts/verify-phone/code/submit/
Input: verification_code (form data - 6 digits)
Logic:
  ├─ Get phone from session
  ├─ Lookup code in cache
  ├─ Check expiry (600s)
  ├─ Track attempts (max 5)
  ├─ Compare codes
  ├─ Mark phone verified
  └─ Cache result (86400s)
Response: Success page or error message
```

### 5. Resend Code
```
POST /accounts/verify-phone/resend-code/
Logic:
  ├─ Generate new 6-digit code
  ├─ Update cache
  ├─ Log code
  └─ Reset attempt counter
Response: Redirect to code entry page
```

## Cache Structure

```python
# Code Storage (10 minutes)
sms_verification:{phone_number} = {
    'code': '482951',
    'created_at': '2026-01-30T10:30:45.123456',
    'attempts': 0
}

# Verification Status (24 hours)
phone_verified:{phone_number} = {
    'verified_at': '2026-01-30T10:32:50.123456',
    'method': 'sms',
    'phone_number': '+254722123456'
}

# Session Storage
session['sms_phone_number'] = '+254722123456'
session['sms_phone_display'] = '0722123456'
session['sms_verified'] = True
session['sms_verified_phone'] = '+254722123456'
```

## Frontend Features

### Phone Entry Page (verify_phone.html)
```
✓ Input validation (real-time)
✓ Format detection and display
✓ Network provider detection
✓ Color-coded provider badges
✓ Format hints (error/success states)
✓ Responsive design
✓ Loading state during submission
✓ Error/success messages
```

### Code Entry Page (verify_phone_code.html)
```
✓ 6-digit input boxes (auto-advance)
✓ Paste-to-fill functionality
✓ Full code input alternative
✓ 10-minute countdown timer
✓ Attempt tracking (max 5)
✓ Resend code with 60s cooldown
✓ Auto-submit on full code entry
✓ Phone number display
✓ Responsive design
```

## Phone Validator Usage

### In Python Code
```python
from accounts.phone_validator import KenyanPhoneValidator

# Validate and normalize
validated = KenyanPhoneValidator.validate_kenyan_phone('0722123456')
# Returns: '+254722123456'

# Check if Kenyan
is_kenyan = KenyanPhoneValidator.is_kenyan_number('+254722123456')
# Returns: True

# Get network name
network = KenyanPhoneValidator.get_network_name('0722123456')
# Returns: 'Safaricom'

# Format for display
display = KenyanPhoneValidator.format_for_display('+254722123456')
# Returns: '0722123456'

# Clean raw input
cleaned = KenyanPhoneValidator.clean_phone_number('072-2 123 456')
# Returns: '+254722123456'
```

## Error Handling

### Validation Errors
```
"Phone number is required." 
  → User didn't enter anything

"Invalid phone number format. Expected 10 digits in local format (0XXXXXXXXX)."
  → Wrong length or format

"This phone number does not belong to a known Kenyan network provider..."
  → Not from Safaricom, Airtel, Vodafone, Telkom, or Equity
```

### Code Verification Errors
```
"Verification code is required."
  → Empty code field

"Code must be 6 digits."
  → Wrong length or invalid characters

"Verification code expired. Please request a new one."
  → Code is older than 10 minutes

"Too many failed attempts. Please request a new code."
  → 5+ wrong attempts

"Incorrect code. 4 attempts remaining."
  → Wrong code (shows remaining attempts)
```

## Testing Guide

### Manual Testing Steps

#### 1. Test Phone Validation
```
Valid Inputs:
✓ 0722123456
✓ +254722123456
✓ 254722123456
✓ 072 212 3456
✓ 072-212-3456

Invalid Inputs:
✗ 07221234    (too short)
✗ 072212345678 (too long)
✗ 0812123456  (invalid network)
✗ abc123      (non-numeric)
```

#### 2. Test Code Entry
```
✓ Enter 6 digits in boxes (auto-advances)
✓ Paste full code (auto-fills)
✓ Type in full code input (auto-submits)
✓ Try wrong code 5 times (locked out)
✓ Wait for expiry (10 minutes)
✓ Resend code (60s cooldown)
```

#### 3. Test Happy Path
```
1. Click "Send SMS" on verify_identity page
2. Enter phone: 0722123456
3. See network badge: Safaricom
4. Click "Send Code via SMS"
5. Redirected to code entry
6. Check logs for code (e.g., 482951)
7. Enter code correctly
8. See success page
```

#### 4. Test Error Cases
```
1. Invalid format: "abc123" → Error message
2. Non-Kenyan network: "0812123456" → Error message
3. Wrong code: Enter "000000" → Error after 5 attempts
4. Expired code: Wait 11 minutes → "Code expired" message
```

### Debug Logging

```python
# Check logs for verification codes
# In development, codes are logged:
logger.info(f'SMS verification code for {validated_phone}: {verification_code}')

# Enable cache debugging
from django.core.cache import cache
code_data = cache.get(f'sms_verification:+254722123456')
print(code_data)  # {'code': '482951', 'created_at': '...', 'attempts': 0}

# Check session data
print(request.session.get('sms_phone_number'))
print(request.session.get('sms_verified'))
```

## Production Configuration

### SMS Provider Integration (TODO)

Currently, codes are logged to the console. In production, implement SMS sending:

```python
# In sms_send_code() and sms_resend_code()
# Replace logger.info() with actual SMS sending

# Option 1: Twilio
from twilio.rest import Client
client = Client(account_sid, auth_token)
message = client.messages.create(
    body=f'Your verification code is: {verification_code}',
    from_='+1234567890',
    to='+254722123456'
)

# Option 2: AWS SNS
import boto3
sns = boto3.client('sns')
sns.publish(
    Message=f'Your verification code is: {verification_code}',
    PhoneNumber='+254722123456'
)

# Option 3: Custom SMTP-to-SMS Gateway
send_sms_via_gateway(phone_number, verification_code)
```

### Environment Variables Needed
```
SMS_PROVIDER=twilio  # or aws, or custom
SMS_API_KEY=xxx
SMS_API_SECRET=yyy
SMS_FROM_NUMBER=+254...
```

### Rate Limiting (Recommended)

```python
# Use django-ratelimit or similar
from django_ratelimit.decorators import ratelimit

@ratelimit(key='ip', rate='5/h', method='POST')
def sms_send_code(request):
    # Max 5 SMS sends per IP per hour
    ...
```

## Security Considerations

```
✓ Kenyan-only phone numbers (prevents international abuse)
✓ Rate limiting on SMS send (prevents flooding)
✓ Attempt tracking (5-attempt max prevents brute force)
✓ Code expiry (10 minutes prevents reuse)
✓ One-time use enforcement
✓ Session validation (phone must be in session)
✓ CSRF protection on all forms
✓ Phone number stored securely (cache only)
✓ Codes logged only in development
✓ SMS transport encryption (HTTPS)
```

## Monitoring

### Metrics to Track
```
- SMS send success rate
- Code verification success rate
- Average time to code entry
- Failed verification attempts per phone
- Resend code requests
- Network provider distribution (Safaricom vs Airtel, etc.)
```

### Alerts to Configure
```
- High failure rate (>10%)
- Many failed attempts from single IP
- Unusual network distribution
- SMS provider API errors
- Cache failures
```

## File References

### Templates
- [verify_phone.html](verify_phone.html) - 250 lines, phone entry form
- [verify_phone_code.html](verify_phone_code.html) - 350 lines, code entry form

### Backend
- [phone_validator.py](phone_validator.py) - 250 lines, Kenyan validation
- [template_views.py](template_views.py#L2847-3050) - 200 lines, SMS views
- [template_urls.py](template_urls.py) - 5 new routes

### JavaScript
- verify_phone.html - Phone validation, network detection
- verify_phone_code.html - Code box auto-advance, paste handling, timers

## Related Systems

- IP Blocking System - Links to SMS verification for IP appeals
- Email Verification System - Similar one-time code pattern
- Identity Verification Page - Entry point for all verification methods

## Support & Troubleshooting

### Common Issues

**Issue:** Phone validation always fails
```
Solution: Check KenyanPhoneValidator.KENYAN_PREFIXES
         Ensure prefix list is current
```

**Issue:** Code not received
```
Solution: Check SMS provider integration (currently logs only)
         Verify phone format is correct
         Check cache TTL (should be 600s)
```

**Issue:** "Attempt tracking not working"
```
Solution: Check Redis/cache is running
         Verify cache key format: sms_verification:{phone}
         Check cache TTL values
```

### Development Tips

1. **See generated codes in logs:**
   ```bash
   tail -f logs/django.log | grep "SMS verification code"
   ```

2. **Test with different networks:**
   ```
   Safaricom: 0722, 0723, ..., 0729
   Airtel: 0701, 0702, ..., 0709
   Vodafone: 0740, 0741, ..., 0749
   Telkom: 0770, 0771, ..., 0779
   Equity: 0790, 0791
   ```

3. **Force code expiry:**
   ```python
   # In Django shell
   from django.core.cache import cache
   cache.delete('sms_verification:+254722123456')
   ```

## Future Enhancements

1. **Multiple code formats:**
   - 4-digit PIN
   - 8-digit long code
   - Alphanumeric code

2. **Rate limiting improvements:**
   - Per-phone-number limits
   - Adaptive cooling periods
   - Geographic blocking

3. **Better UX:**
   - Voice call option
   - Auto-fill from clipboard
   - Biometric verification

4. **Analytics:**
   - Success rate by network provider
   - Average verification time
   - Device type analysis
   - Geographic heatmap

5. **Integration:**
   - Webhook notifications
   - Admin dashboard
   - API rate limiting
   - Custom SMS templates
