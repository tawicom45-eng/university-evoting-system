# SMS Verification - Quick Reference

## 30-Second Overview

Users can now verify their identity using Kenyan phone numbers. System validates that phone numbers belong to known Kenyan networks (Safaricom, Airtel, Vodafone, Telkom, Equity), generates a 6-digit code via SMS, and marks phone as verified.

```
verify_identity → Send SMS → Enter Phone → Get Code → Verify → ✅
```

## Routes at a Glance

| Route | Method | Purpose |
|-------|--------|---------|
| `/accounts/verify-phone/` | GET/POST | Phone number entry |
| `/accounts/verify-phone/send-code/` | POST | Send SMS code |
| `/accounts/verify-phone/code/` | GET/POST | Code entry page |
| `/accounts/verify-phone/code/submit/` | POST | Verify code |
| `/accounts/verify-phone/resend-code/` | POST | Resend code |

## Quick Code Examples

### Validate Phone Number
```python
from accounts.phone_validator import KenyanPhoneValidator

# Validate and get E.164 format
phone = KenyanPhoneValidator.validate_kenyan_phone('0722123456')
# Returns: '+254722123456'

# Get network provider
network = KenyanPhoneValidator.get_network_name('0722123456')
# Returns: 'Safaricom'

# Format for display
display = KenyanPhoneValidator.format_for_display('+254722123456')
# Returns: '0722123456'
```

### Generate & Check Code
```python
import secrets
from django.core.cache import cache

# Generate code
code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])

# Store in cache (10 min expiry)
cache.set(f'sms_verification:{phone}', {
    'code': code,
    'created_at': timezone.now().isoformat(),
    'attempts': 0
}, 600)

# Retrieve and verify
data = cache.get(f'sms_verification:{phone}')
if data and data['code'] == user_entered_code:
    print("Code is correct!")
```

## Phone Number Formats

### Accepted Inputs
```
✓ 0722123456          (10 digits, local)
✓ +254722123456       (13 chars, international)
✓ 254722123456        (12 chars, no +)
✓ 072 212 3456        (with spaces - auto-cleaned)
✓ 072-212-3456        (with hyphens - auto-cleaned)
```

### Network Prefixes
```
Safaricom:  0722-0729 (8 prefixes)
Airtel:     0701-0709 (9 prefixes)
Vodafone:   0740-0749 (10 prefixes)
Telkom:     0770-0779 (10 prefixes)
Equity:     0790-0791 (2 prefixes)
```

## Testing

### Test Happy Path
```bash
# 1. Open browser
http://localhost:8000/accounts/verify-identity/

# 2. Click "Send SMS"
# → Redirects to /accounts/verify-phone/

# 3. Enter phone
0722123456

# 4. Click "Send Code via SMS"
# → Stores code in cache and logs it
# → Redirects to /accounts/verify-phone/code/

# 5. Check logs for code
grep "SMS verification code" logs/django.log

# 6. Enter code and click verify
# → Success page displays
```

### Test Phone Validation
```python
# Valid
✓ KenyanPhoneValidator.validate_kenyan_phone('0722123456')
✓ KenyanPhoneValidator.validate_kenyan_phone('+254722123456')

# Invalid (will raise ValidationError)
✗ KenyanPhoneValidator.validate_kenyan_phone('0712123456')  # Not Kenyan
✗ KenyanPhoneValidator.validate_kenyan_phone('abc')          # Non-numeric
✗ KenyanPhoneValidator.validate_kenyan_phone('072212')       # Too short
```

## Frontend Features

### Phone Entry (verify_phone.html)
```
Input: Phone number in any format
├─ Real-time format validation
├─ Network detection (shows badge)
├─ Error messages if invalid
└─ Auto-focus on page load
```

### Code Entry (verify_phone_code.html)
```
Options:
├─ 6 individual boxes (auto-advances to next)
├─ Full code input (at bottom)
└─ Paste full code (auto-fills boxes)

Features:
├─ 10-minute countdown timer
├─ Resend code (60s cooldown)
├─ Attempt tracking (max 5)
└─ Auto-submit on full entry
```

## Database/Cache

### Cache Keys
```
sms_verification:{phone}      (600s)   Code + metadata
phone_verified:{phone}        (86400s) Verification status
```

### Session Keys
```
sms_phone_number      E.164 format (+254...)
sms_phone_display     Display format (0...)
sms_verified          Boolean flag
sms_verified_phone    E.164 format
```

## Production Setup

### SMS Provider (Not Yet Implemented)
```python
# Currently: Logs code to console
logger.info(f'SMS verification code for {phone}: {code}')

# TODO: Implement one of:
# - Twilio
# - AWS SNS
# - Custom SMTP-to-SMS
# - Local SMS gateway

# Set env var:
SMS_PROVIDER=twilio
SMS_API_KEY=xxx
```

### Rate Limiting (Recommended)
```bash
# Install django-ratelimit
pip install django-ratelimit

# Add to view:
@ratelimit(key='ip', rate='5/h')
def sms_send_code(request):
    # Max 5 SMS per IP per hour
```

### Monitoring
```
Watch for:
- SMS send failures
- High incorrect-code rate
- Many resend requests
- Unusual network distribution
```

## Error Messages

| Message | Cause | Fix |
|---------|-------|-----|
| Phone number required | Empty input | Enter phone |
| Invalid phone format | Wrong length | Use 0XXXXXXXXX format |
| Not a Kenyan number | Wrong network | Use Safaricom, Airtel, etc. |
| Code expired | > 10 minutes | Request new code |
| Invalid code | Wrong digits | Check SMS and retry |
| Too many attempts | 5+ wrong tries | Request new code |

## Architecture

```
verify_identity.html
        ↓ Click "Send SMS"
    sms_verification_page()
        ↓ GET /accounts/verify-phone/
    verify_phone.html (display)
        ↓ User enters phone + clicks button
    sms_send_code()
        ↓ POST /accounts/verify-phone/send-code/
        ├─ Validate with KenyanPhoneValidator
        ├─ Generate 6-digit code
        ├─ Store in cache (600s)
        └─ Store phone in session
        ↓ Redirect to code page
    sms_verify_code_page()
        ↓ GET /accounts/verify-phone/code/
    verify_phone_code.html (display)
        ↓ User enters code + clicks button
    sms_verify_code_submit()
        ↓ POST /accounts/verify-phone/code/submit/
        ├─ Get code from cache
        ├─ Compare with user input
        ├─ Track attempts
        └─ Mark verified in cache
        ↓
    identity_verification_complete.html ✅
```

## Integration with IP Appeal Flow

```
IP Blocked Page
    ↓ Click "Submit Appeal"
Verify Identity Page
    ↓ Click "Send SMS"
SMS Phone Entry
    ↓ Enter Kenyan phone
Code Entry
    ↓ Enter 6-digit code
Success Page ✅
    ↓ IP restriction can be lifted
```

## Files Modified/Created

### New Files
- `accounts/phone_validator.py` (250 lines)
- `templates/accounts/verify_phone.html` (250 lines)
- `templates/accounts/verify_phone_code.html` (350 lines)

### Modified Files
- `accounts/template_views.py` (added 5 functions)
- `accounts/template_urls.py` (added 5 routes + imports)
- `templates/accounts/verify_identity.html` (updated verifyPhone())

### Documentation
- `SMS_VERIFICATION_IMPLEMENTATION_GUIDE.md` (comprehensive)
- `SMS_VERIFICATION_QUICK_REFERENCE.md` (this file)

## Debugging Tips

### Check if phone is valid
```python
from accounts.phone_validator import KenyanPhoneValidator
try:
    validated = KenyanPhoneValidator.validate_kenyan_phone('0722123456')
    print(f"Valid: {validated}")
except Exception as e:
    print(f"Invalid: {e}")
```

### Check cached code
```python
from django.core.cache import cache
data = cache.get('sms_verification:+254722123456')
print(data)  # {'code': '482951', 'created_at': '...', 'attempts': 0}
```

### Check session data
```python
print(request.session.get('sms_phone_number'))
print(request.session.get('sms_verified'))
```

### View logs
```bash
# All SMS codes (development only)
grep "SMS verification code" logs/django.log

# Specific phone
grep "SMS verification code for +254722123456" logs/django.log
```

## Known Limitations

1. **SMS Provider Not Integrated**
   - Currently logs codes to console only
   - TODO: Implement Twilio, AWS SNS, or custom gateway

2. **Rate Limiting Not Built-In**
   - Can be overwhelmed by requests
   - Recommend nginx/WAF level limiting or django-ratelimit

3. **No Analytics Dashboard**
   - No built-in metrics/monitoring
   - Need external APM for production

4. **No Custom Templates**
   - SMS message text is hardcoded
   - No template system for SMS content

## Next Steps

1. ✅ Implement phone validation ← DONE
2. ✅ Create SMS entry forms ← DONE  
3. ✅ Add verification logic ← DONE
4. 📋 Integrate SMS provider (Twilio/AWS SNS)
5. 📋 Add rate limiting
6. 📋 Set up monitoring/analytics
7. 📋 Create admin dashboard for verified users
8. 📋 Implement phone unverification

## Quick Deploy Checklist

- [ ] Copy new files to production
- [ ] Update template_views.py and template_urls.py
- [ ] No database migrations needed
- [ ] Redis/cache must be running
- [ ] Test complete flow in staging
- [ ] Configure SMS provider (when ready)
- [ ] Set up rate limiting (recommended)
- [ ] Monitor logs for issues

## Support

For issues or questions:
1. Check logs: `grep "sms" logs/django.log`
2. Test validation: Run phone validator tests
3. Check cache: Verify Redis is running
4. Review phone formats: Ensure user input is Kenyan
