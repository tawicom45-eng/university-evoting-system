# Identity Email Verification - Complete Flow Diagram

## User Journey Map

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    USER BLOCKED BY IP GEOLOCATION                       │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ Visits application from non-Kenyan IP
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        IP_BLOCKED PAGE                                  │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ Your IP Address: 192.0.2.1 (Not in Kenya)                      │  │
│  │ Status: BLOCKED - Regional Restriction Applied                 │  │
│  │                                                                  │  │
│  │ To access the voting system, you can:                           │  │
│  │ 1. Use a VPN configured for Kenya                              │  │
│  │ 2. Move to a location in Kenya                                 │  │
│  │ 3. Submit an appeal for identity verification                  │  │
│  │                                                                  │  │
│  │ [  SUBMIT APPEAL  ]                                             │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                    Click "SUBMIT APPEAL" Button
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    VERIFY IDENTITY PAGE                                 │
│  /accounts/verify-identity/                                             │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ Choose Verification Method:                                      │  │
│  │                                                                  │  │
│  │ ○ Email Verification          [FASTEST - Use this]             │  │
│  │   └─ Receive a one-click link in your email                    │  │
│  │                                                                  │  │
│  │ ○ Phone Verification          [Coming Soon]                    │  │
│  │ ○ Security Questions          [Coming Soon]                    │  │
│  │ ○ Government ID Upload         [Coming Soon]                    │  │
│  │                                                                  │  │
│  │ [  SEND EMAIL  ]                                                │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
           Click "SEND EMAIL" or Email option
                                    │
                                    ▼
                        ┌─────────────────────┐
                        │   API CALL          │
                        │   POST /api/auth/   │
                        │   send-verification/│
                        └─────────────────────┘
                                    │
                    Generate Token & Send Email
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     EMAIL VERIFICATION (in inbox)                       │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ From: noreply@evoting.university.ac.ke                          │  │
│  │ Subject: Email Verification Required - University eVoting       │  │
│  │                                                                  │  │
│  │ Dear User,                                                       │  │
│  │                                                                  │  │
│  │ Your verification code is: 482951                              │  │
│  │                                                                  │  │
│  │ Or click the link below to verify immediately:                 │  │
│  │ /accounts/verify-identity/email/post/                          │  │
│  │     ?email=user@example.com                                     │  │
│  │     &token=h7K9mP2xL_8qR3vN_5sT1wU                            │  │
│  │                                                                  │  │
│  │ This link expires in 24 hours.                                 │  │
│  │ Valid only once.                                                │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                    User clicks email link
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                   AUTO-POST LANDING PAGE                                │
│                   /accounts/verify-identity/email/post/                 │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                        ⏳ LOADING                                │  │
│  │                                                                  │  │
│  │                    ✉️  Verifying Email...                       │  │
│  │                                                                  │  │
│  │ Please wait while we verify your email address.                │  │
│  │ This will only take a moment.                                   │  │
│  │                                                                  │  │
│  │              ●  ●  ●  (animated dots)                          │  │
│  │                                                                  │  │
│  │ [HIDDEN FORM]                                                   │  │
│  │ <form method="POST" action="/email/verify/post/consume/">      │  │
│  │   <input name="email" value="user@example.com">                │  │
│  │   <input name="token" value="h7K9mP2xL_8qR3vN_5sT1wU">        │  │
│  │   <input type="submit">                                         │  │
│  │ </form>                                                          │  │
│  │                                                                  │  │
│  │ [Auto-submits after 1.5 seconds]                               │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                    Form auto-submits via JavaScript
                                    │
                                    ▼
                        ┌─────────────────────┐
                        │   FORM SUBMIT       │
                        │   POST              │
                        │   /email/verify/    │
                        │   post/consume/     │
                        └─────────────────────┘
                                    │
                Backend validates token and marks as used
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                 IDENTITY VERIFICATION COMPLETE                          │
│                 /accounts/verify-identity/complete/                     │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                                                                  │  │
│  │                          ✅                                     │  │
│  │                                                                  │  │
│  │                 Identity Verified!                              │  │
│  │                                                                  │  │
│  │ Your email has been successfully verified. You can now          │  │
│  │ proceed with your appeal request.                               │  │
│  │                                                                  │  │
│  │ Verified Email Address:                                         │  │
│  │ ┌────────────────────────────────────────────────────────────┐ │  │
│  │ │ user@example.com                                           │ │  │
│  │ └────────────────────────────────────────────────────────────┘ │  │
│  │                                                                  │  │
│  │ What Happens Next:                                              │  │
│  │ 1. Your identity has been confirmed through email verification │  │
│  │ 2. Your appeal request has been submitted to our support team  │  │
│  │ 3. You will receive an email with the status within 24 hours   │  │
│  │ 4. Once approved, your IP address restriction will be lifted   │  │
│  │                                                                  │  │
│  │ [  GO TO DASHBOARD  ]  [  HELP CENTER  ]                       │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                User can now access dashboard
                                    │
                                    ▼
                  ✅ IP BLOCK APPEAL SUBMITTED
                     (Admin reviews request)
```

## Technical Data Flow

```
┌──────────────────────────────────────────────────────────────────────┐
│                          USER ACTION LAYER                            │
└──────────────────────────────────────────────────────────────────────┘
  1. Click "Submit Appeal"
  2. Select "Email" verification
  3. Click "Send Email"
  4. Check email and click link
  5. Auto-submit page loads
  6. Auto-submit form (1.5s)
  7. Success page displays
        │
        ├────► verify_identity.html
        ├────► identity_verify_auto_post.html
        └────► identity_verification_complete.html

┌──────────────────────────────────────────────────────────────────────┐
│                          BACKEND LAYER                                │
└──────────────────────────────────────────────────────────────────────┘
  API Endpoints:
  POST /api/auth/send-verification/
    └─► send_verification_email()
        ├─► Generate token: secrets.token_urlsafe(32)
        ├─► Create DB record: EmailVerificationToken
        ├─► Cache token: email_verification:{email}
        └─► Send Email: render_to_string() + send_mail()

  GET /accounts/verify-identity/email/post/?email=X&token=Y
    └─► identity_verify_auto_post()
        ├─► Extract email & token from URL
        ├─► Render identity_verify_auto_post.html
        └─► JavaScript auto-submits after 1.5s

  POST /accounts/email/verify/post/consume/
    └─► email_verify_post_consume()
        ├─► Extract email & token from form
        ├─► Query DB: EmailVerificationToken.filter(email, token, used=False)
        ├─► Validate: is_valid() checks expiry (24h)
        ├─► Mark used: token_obj.used = True
        ├─► Set cache: email_verified:{email}
        └─► Render identity_verification_complete.html

┌──────────────────────────────────────────────────────────────────────┐
│                          DATA LAYER                                   │
└──────────────────────────────────────────────────────────────────────┘
  Database:
  accounts_emailverificationtoken
    ├─ id (PK)
    ├─ email (EmailField, unique_together with token)
    ├─ token (CharField, unique, 43 chars)
    ├─ used (BooleanField, default=False, indexed)
    ├─ created_at (DateTimeField, auto_now_add)
    ├─ expires_at (DateTimeField, created_at + 24h)
    └─ metadata (JSONField)
         ├─ email_ip
         ├─ user_agent
         └─ used_at (set when consumed)

  Cache (Redis):
  email_verification:{email} → { code, token, expires_at }
  email_verified:{email} → { verified_at, method, verification_method }
  
  Email:
  Subject: [Email Verification Required - University eVoting System]
  Body: [Code + Link + Expiry Info + Support Contact]

┌──────────────────────────────────────────────────────────────────────┐
│                          FILE STRUCTURE                               │
└──────────────────────────────────────────────────────────────────────┘
accounts/
├─ template_views.py
│  ├─ identity_verify_auto_post()        # GET landing page
│  ├─ identity_verification_complete()   # GET/POST success page
│  └─ email_verify_post_consume()        # POST token consumer
├─ template_urls.py
│  ├─ path('verify-identity/email/post/', ...)
│  ├─ path('verify-identity/complete/', ...)
│  └─ path('email/verify/post/consume/', ...)
├─ api_views.py
│  └─ send_verification_email()          # POST /api/auth/send-verification/
├─ models_voting.py
│  └─ EmailVerificationToken model
└─ models_auth.py (or similar)

templates/accounts/
├─ verify_identity.html                 # Main verification page
├─ identity_verify_auto_post.html        # Auto-submitting loading page
└─ identity_verification_complete.html   # Success page
```

## Token Lifecycle

```
┌──────────────────────────────┐
│  TOKEN GENERATION            │
│  (API endpoint called)       │
│                              │
│  1. Generate token           │
│  2. Create DB record         │
│  3. Cache token              │
│  4. Send email               │
│  5. Return success           │
└──────────────────────────────┘
         │
         │ User clicks email link
         │
         ▼
┌──────────────────────────────┐
│  TOKEN VALIDATION            │
│  (Form auto-submitted)       │
│                              │
│  1. Lookup in DB by          │
│     email + token            │
│  2. Check used = False       │
│  3. Check expires_at >       │
│     current time             │
│  4. Return valid/invalid     │
└──────────────────────────────┘
         │
         │ Valid token found
         │
         ▼
┌──────────────────────────────┐
│  TOKEN CONSUMPTION           │
│  (Consumption endpoint)      │
│                              │
│  1. Set used = True          │
│  2. Set metadata.used_at     │
│  3. Save to DB               │
│  4. Delete from cache        │
│  5. Set email_verified cache │
│  6. Return success page      │
└──────────────────────────────┘
         │
         │ Show success page
         │
         ▼
┌──────────────────────────────┐
│  TOKEN INACTIVE              │
│  (If expired or reused)      │
│                              │
│  - Cannot be used again      │
│  - User must request new     │
│  - Expired after 24 hours    │
│  - Mark as invalid           │
└──────────────────────────────┘
```

## Sequence Diagram

```
USER          BROWSER           BACKEND          DATABASE         EMAIL
 │               │                │                │               │
 │ Click Appeal  │                │                │               │
 ├──────────────►│                │                │               │
 │               │ GET /verify-   │                │               │
 │               │ identity/      │                │               │
 │               ├───────────────►│                │               │
 │               │                │ Render Page    │               │
 │               │                │                │               │
 │               │◄───────────────┤                │               │
 │               │ verify_id.html │                │               │
 │               │◄───────────────┤                │               │
 │               │                │                │               │
 │ Click Send    │                │                │               │
 │ Email         │                │                │               │
 ├──────────────►│                │                │               │
 │               │ POST /api/     │                │               │
 │               │ auth/send-     │                │               │
 │               │ verification/  │                │               │
 │               ├───────────────►│                │               │
 │               │                │ Generate token │               │
 │               │                │ (secrets....)  │               │
 │               │                │                │               │
 │               │                │ INSERT token   │               │
 │               │                ├───────────────►│               │
 │               │                │                │ Token stored  │
 │               │                │◄───────────────┤               │
 │               │                │                │               │
 │               │                │ Send email     │               │
 │               │                ├──────────────────────────────► │
 │               │                │                │               │
 │               │                │                │        Email  │
 │               │                │                │       delivered
 │               │                │                │               │
 │               │◄───────────────┤                │               │
 │               │ Success (link) │                │               │
 │◄──────────────┤                │                │               │
 │               │                │                │               │
 │ Check email,  │                │                │               │
 │ click link    │                │                │               │
 ├──────────────►│                │                │               │
 │               │ GET /verify-   │                │               │
 │               │ identity/      │                │               │
 │               │ email/post/    │                │               │
 │               │ ?email=X       │                │               │
 │               │ &token=Y       │                │               │
 │               ├───────────────►│                │               │
 │               │                │ Extract params │               │
 │               │                │ Render auto-   │               │
 │               │                │ post page      │               │
 │               │                │                │               │
 │               │◄───────────────┤                │               │
 │               │ HTML + JS      │                │               │
 │               │◄───────────────┤                │               │
 │               │                │                │               │
 │ [Page shows   │                │                │               │
 │  loading]     │                │                │               │
 │               │ [After 1.5s]   │                │               │
 │               │ Auto-POST form │                │               │
 │               │ to /email/     │                │               │
 │               │ verify/post/   │                │               │
 │               │ consume/       │                │               │
 │               ├───────────────►│                │               │
 │               │                │ Extract params │               │
 │               │                │ Lookup token   │               │
 │               │                ├───────────────►│               │
 │               │                │                │ Find token    │
 │               │                │◄───────────────┤               │
 │               │                │                │               │
 │               │                │ Validate token │               │
 │               │                │ (not expired,  │               │
 │               │                │  not used)     │               │
 │               │                │                │               │
 │               │                │ UPDATE         │               │
 │               │                │ set used=True  │               │
 │               │                ├───────────────►│               │
 │               │                │                │ Mark used     │
 │               │                │◄───────────────┤               │
 │               │                │                │               │
 │               │◄───────────────┤                │               │
 │               │ Complete page  │                │               │
 │               │◄───────────────┤                │               │
 │               │                │                │               │
 │ ✅ Success!   │                │                │               │
 │               │                │                │               │
```

## Error Handling Flow

```
POST /accounts/email/verify/post/consume/
    │
    ├─ Missing email or token?
    │  └─► 400 Error: "Missing verification parameters"
    │
    ├─ Token not found in DB?
    │  └─► Check cache
    │      ├─ Cache empty?
    │      │  └─► 400 Error: "Verification link expired"
    │      └─ Cache valid?
    │         └─► Continue to consume
    │
    ├─ Token found but already used?
    │  └─► 400 Error: "Invalid verification token"
    │
    ├─ Token found but expired?
    │  └─► 400 Error: "Verification link expired"
    │
    └─ Token valid?
       ├─ Mark token used
       ├─ Set cache email_verified:{email}
       └─► 200 Success: Show completion page
```

## Security Checklist

```
✅ Token Generation
   ├─ Use secrets.token_urlsafe(32)
   ├─ Store in DB
   ├─ Hash not required for transport (HTTPS)
   └─ 43-character URL-safe base64

✅ Token Validation
   ├─ Email + Token pair matching
   ├─ Used flag checking
   ├─ Expiry checking (24 hours)
   └─ Database lookup verification

✅ Token Consumption
   ├─ Mark used in DB immediately
   ├─ Log timestamp in metadata
   ├─ Clear from cache
   └─ Cannot be reused

✅ Transport Security
   ├─ HTTPS only for email links
   ├─ No credentials in URL
   ├─ Token expires quickly (24h)
   └─ Rate limiting on email send

✅ CSRF Protection
   ├─ All forms include CSRF token
   ├─ POST endpoints verify CSRF
   └─ Auto-post form includes token

✅ Logging & Monitoring
   ├─ Log all token generation
   ├─ Log all token consumption
   ├─ Monitor for suspicious patterns
   └─ Alert on multiple failed attempts
```
