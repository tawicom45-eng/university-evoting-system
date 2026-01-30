from django.db import models
from django.conf import settings
from django.utils import timezone
import json


class SecurityQuestionSubmission(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    answers = models.TextField(help_text='JSON of answers')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    submitted_at = models.DateTimeField(default=timezone.now)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, related_name='+', on_delete=models.SET_NULL)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"SecurityQuestionSubmission(user={self.user}, status={self.status})"

    def get_answers(self):
        try:
            return json.loads(self.answers)
        except Exception:
            return {}


class SecurityQuestion(models.Model):
    """Admin-manageable security questions presented to users for identity verification."""
    text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0, help_text='Sorting order')
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"Q{self.order}: {self.text[:60]}"


class BlockedIP(models.Model):
    ip_address = models.CharField(max_length=80, unique=True)
    reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"BlockedIP({self.ip_address})"


class GovernmentIDUpload(models.Model):
    """
    Stores government ID uploads for identity verification (Kenyan IDs only).
    Supports both front and back sides of the ID for complete verification.
    """
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_VERIFICATION_FAILED = 'verification_failed'
    STATUS_INCOMPLETE = 'incomplete'  # Missing front or back

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending Verification'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected - Not Kenyan ID'),
        (STATUS_VERIFICATION_FAILED, 'Verification Failed'),
        (STATUS_INCOMPLETE, 'Incomplete - Missing Side'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='government_id_uploads')
    
    # Front side (contains main ID number, name, DOB)
    front_image = models.ImageField(upload_to='government_ids/front/%Y/%m/%d/', null=True, blank=True)
    front_verified = models.BooleanField(default=False, help_text='Whether front side passed validation')
    front_verification_details = models.JSONField(default=dict, blank=True)
    
    # Back side (contains security features, hologram, etc.)
    back_image = models.ImageField(upload_to='government_ids/back/%Y/%m/%d/', null=True, blank=True)
    back_verified = models.BooleanField(default=False, help_text='Whether back side passed validation')
    back_verification_details = models.JSONField(default=dict, blank=True)
    
    # Extracted information from both sides
    id_number = models.CharField(max_length=20, blank=True, help_text='Extracted ID number from front')
    first_name = models.CharField(max_length=100, blank=True, help_text='Extracted first name from front')
    last_name = models.CharField(max_length=100, blank=True, help_text='Extracted last name from front')
    date_of_birth = models.DateField(null=True, blank=True, help_text='Extracted DOB from front')
    
    # Overall status
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default=STATUS_PENDING)
    overall_verification_details = models.JSONField(default=dict, blank=True, help_text='Combined verification results')
    
    uploaded_at = models.DateTimeField(default=timezone.now)
    verified_at = models.DateTimeField(null=True, blank=True)
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, related_name='reviewed_government_ids', on_delete=models.SET_NULL)
    rejection_reason = models.CharField(max_length=500, blank=True, help_text='Reason for rejection')

    class Meta:
        ordering = ['-uploaded_at']
        indexes = [
            models.Index(fields=['user', '-uploaded_at']),
            models.Index(fields=['status']),
            models.Index(fields=['id_number']),
        ]

    def __str__(self):
        return f"GovernmentIDUpload(user={self.user}, status={self.status}, id={self.id_number})"

    def is_complete(self):
        """Check if both front and back images are uploaded."""
        return bool(self.front_image and self.back_image)
    
    def is_both_sides_verified(self):
        """Check if both sides passed verification."""
        return self.front_verified and self.back_verified
    
    def get_verification_summary(self):
        """Return human-readable verification summary."""
        return {
            'front_status': 'Verified' if self.front_verified else 'Not Verified',
            'back_status': 'Verified' if self.back_verified else 'Not Verified',
            'overall': self.overall_verification_details.get('summary', 'No details available'),
            'id_number': self.id_number,
            'name': f"{self.first_name} {self.last_name}".strip() if self.first_name or self.last_name else 'Unknown',
            'dob': self.date_of_birth.isoformat() if self.date_of_birth else 'Unknown',
        }


class IDUploadAttempt(models.Model):
    """Track government ID upload attempts to enforce 3-attempt limit."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='id_upload_attempts')
    attempt_count = models.PositiveIntegerField(default=0)
    last_attempt_at = models.DateTimeField(null=True, blank=True)
    max_attempts = 3
    
    class Meta:
        verbose_name = 'ID Upload Attempt'
        verbose_name_plural = 'ID Upload Attempts'
    
    def __str__(self):
        return f"IDUploadAttempt(user={self.user}, count={self.attempt_count}/{self.max_attempts})"
    
    def increment_attempt(self):
        """Increment attempt counter."""
        self.attempt_count += 1
        self.last_attempt_at = timezone.now()
        self.save()
        return self.attempt_count
    
    def has_attempts_remaining(self):
        """Check if user still has upload attempts."""
        return self.attempt_count < self.max_attempts
    
    def reset_attempts(self):
        """Reset attempt counter on successful upload."""
        self.attempt_count = 0
        self.last_attempt_at = timezone.now()
        self.save()


class SuspensionLog(models.Model):
    """Track user suspensions for security compliance."""
    REASON_IDENTITY_VERIFICATION_FAILED = 'identity_verification_failed'
    REASON_EMAIL_VERIFICATION_FAILED = 'email_verification_failed'
    REASON_PHONE_VERIFICATION_FAILED = 'phone_verification_failed'
    REASON_SECURITY_QUESTIONS_FAILED = 'security_questions_failed'
    REASON_ADMIN_ACTION = 'admin_action'
    REASON_SUSPICIOUS_ACTIVITY = 'suspicious_activity'
    
    REASON_CHOICES = [
        (REASON_IDENTITY_VERIFICATION_FAILED, 'Identity Verification Failed (3 attempts)'),
        (REASON_EMAIL_VERIFICATION_FAILED, 'Email Verification Failed'),
        (REASON_PHONE_VERIFICATION_FAILED, 'Phone Verification Failed'),
        (REASON_SECURITY_QUESTIONS_FAILED, 'Security Questions Failed'),
        (REASON_ADMIN_ACTION, 'Admin Action'),
        (REASON_SUSPICIOUS_ACTIVITY, 'Suspicious Activity'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='suspension_logs')
    reason = models.CharField(max_length=50, choices=REASON_CHOICES)
    description = models.TextField(blank=True)
    suspended_at = models.DateTimeField(default=timezone.now)
    suspended_until = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    unsuspended_at = models.DateTimeField(null=True, blank=True)
    unsuspended_reason = models.CharField(max_length=255, blank=True)
    
    class Meta:
        ordering = ['-suspended_at']
        indexes = [
            models.Index(fields=['user', '-suspended_at']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"SuspensionLog(user={self.user}, reason={self.reason}, until={self.suspended_until})"
    
    def is_suspension_expired(self):
        """Check if suspension period has ended."""
        return timezone.now() >= self.suspended_until
    
    def unsuspend(self, reason='Suspension period expired'):
        """Mark suspension as ended."""
        self.is_active = False
        self.unsuspended_at = timezone.now()
        self.unsuspended_reason = reason
        self.save()
import uuid
import secrets
from django.db import models
from django.conf import settings
from django.contrib.auth import get_user_model
from .models_user import User  # ensure custom user is loaded


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    student_id = models.CharField(max_length=64, blank=True, null=True, unique=True)
    ROLE_CHOICES = [
        ("student", "Student"),
        ("staff", "Staff"),
        ("admin", "Admin"),
        ("candidate", "Candidate"),
        ("committee", "Committee"),
        ("whistleblower", "Whistleblower"),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")

    STATUS_ACTIVE = 'active'
    STATUS_SUSPENDED = 'suspended'
    STATUS_ARCHIVED = 'archived'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_SUSPENDED, 'Suspended'),
        (STATUS_ARCHIVED, 'Archived'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)

    campus = models.CharField(max_length=100, blank=True)
    faculty = models.CharField(max_length=100, blank=True)

    # Suspension tracking
    is_suspended = models.BooleanField(default=False, help_text='Whether user is currently suspended')
    suspension_until = models.DateTimeField(null=True, blank=True, help_text='When suspension expires')
    suspension_reason = models.CharField(max_length=500, blank=True, help_text='Reason for suspension')

    # Generic attributes for ABAC and integrations
    attributes = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'is_suspended']),
            models.Index(fields=['suspension_until']),
        ]

    def __str__(self):
        return f"{self.user.username} ({self.role})"

    def is_suspension_active(self):
        """Check if user is currently under active suspension."""
        if not self.is_suspended:
            return False
        if self.suspension_until is None:
            return True
        return timezone.now() < self.suspension_until

    def suspend(self, reason, duration_days=30):
        """Suspend user for specified duration (default 30 days)."""
        self.is_suspended = True
        self.suspension_reason = reason
        self.suspension_until = timezone.now() + timezone.timedelta(days=duration_days)
        self.status = self.STATUS_SUSPENDED
        self.save()
        
        # Log the suspension
        SuspensionLog.objects.create(
            user=self.user,
            reason=SuspensionLog.REASON_IDENTITY_VERIFICATION_FAILED if 'verification' in reason.lower() else SuspensionLog.REASON_ADMIN_ACTION,
            description=reason,
            suspended_until=self.suspension_until
        )

    def unsuspend(self):
        """Remove suspension."""
        self.is_suspended = False
        self.status = self.STATUS_ACTIVE
        self.save()
        
        # Log unsuspension
        if self.suspension_logs.filter(is_active=True).exists():
            log = self.suspension_logs.filter(is_active=True).first()
            log.unsuspend()


# Authentication session and refresh token models
class AuthSession(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    session_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    device = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    revoked = models.BooleanField(default=False)

    def __str__(self):
        return f"Session {self.session_id} for {self.user} ({'revoked' if self.revoked else 'active'})"


class RefreshToken(models.Model):
    session = models.ForeignKey(AuthSession, on_delete=models.CASCADE, related_name="refresh_tokens")
    token_id = models.UUIDField(default=uuid.uuid4, editable=False)
    token_hash = models.CharField(max_length=256)
    created_at = models.DateTimeField(auto_now_add=True)
    rotated = models.BooleanField(default=False)

    class Meta:
        indexes = [models.Index(fields=["token_id"]) ]

    def __str__(self):
        return f"RefreshToken {self.token_id} (rotated={self.rotated})"


class RevokedAccessToken(models.Model):
    """Tracks issued access tokens and their revocation state (simple JTI revocation list).

    This is intentionally simple for the POC: store a UUID JTI, link to an auth session and allow
    marking revoked when refresh-token misuse is detected.
    """
    jti = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    session = models.ForeignKey(AuthSession, on_delete=models.CASCADE, related_name="access_tokens")
    issued_at = models.DateTimeField(auto_now_add=True)
    revoked = models.BooleanField(default=False)
    revoked_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"AccessToken {self.jti} (revoked={self.revoked})"


# MFA devices (TOTP + WebAuthn)
class MFATOTPDevice(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="totp_devices")
    label = models.CharField(max_length=100, blank=True)
    secret = models.CharField(max_length=256)  # encrypted token (Fernet) stored as text
    confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"TOTP device {self.label} for {self.user} (confirmed={self.confirmed})"

    @property
    def plaintext_secret(self):
        """Return decrypted secret (plaintext base32) or None if decryption fails."""
        try:
            from .crypto import decrypt_secret
            return decrypt_secret(self.secret)
        except Exception:
            return None

    def save(self, *args, **kwargs):
        # Ensure the secret is stored encrypted. If it already decrypts with configured keys,
        # leave it as-is. Otherwise assume it's plaintext and encrypt with the current key.
        from .crypto import encrypt_secret, decrypt_secret
        if self.secret:
            needs_encrypt = False
            try:
                # If decrypt succeeds, it is already encrypted with a known key
                _ = decrypt_secret(self.secret)
            except Exception:
                needs_encrypt = True
            if needs_encrypt:
                try:
                    self.secret = encrypt_secret(self.secret)
                except Exception:
                    # If encryption fails, raise to avoid saving plaintext silently
                    raise
        super().save(*args, **kwargs)


class WebAuthnCredential(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="webauthn_credentials")
    credential_id = models.BinaryField()
    public_key = models.TextField()
    sign_count = models.IntegerField(default=0)
    label = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"WebAuthn credential {self.label} for {self.user}"


class QRLoginToken(models.Model):
    """Admin-issued signed QR tokens for passwordless login (one-time use)."""
    token = models.TextField()
    token_hash = models.CharField(max_length=128, db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='qr_login_tokens')
    issued_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='issued_qr_login_tokens')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    used = models.BooleanField(default=False)

    def __str__(self):
        return f"QRLoginToken for {self.user} (used={self.used})"


class TrustedDevice(models.Model):
    """Represents a trusted device that can be remembered for a user.

    This model is intentionally simple for the POC: store a device fingerprint,
    optional human-friendly `name`, structured `device_info` and a `trusted`
    flag. Trusted devices can be revoked by users or admins.
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='trusted_devices')
    name = models.CharField(max_length=150, blank=True)
    device_fingerprint = models.CharField(max_length=255, db_index=True)
    device_info = models.JSONField(default=dict, blank=True)
    trusted = models.BooleanField(default=True)
    last_used = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    revoked = models.BooleanField(default=False)

    class Meta:
        indexes = [models.Index(fields=['user', 'device_fingerprint'])]

    def __str__(self):
        return f"TrustedDevice {self.name or self.device_fingerprint} for {self.user} (revoked={self.revoked})"
    # The model below was an older duplicate; consolidated to a single TrustedDevice above.


# Whistleblower reports and attachments
class WhistleblowerReport(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_UNDER_REVIEW = 'under-review'
    STATUS_RESOLVED = 'resolved'
    STATUS_CLOSED = 'closed'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_UNDER_REVIEW, 'Under Review'),
        (STATUS_RESOLVED, 'Resolved'),
        (STATUS_CLOSED, 'Closed'),
    ]

    SEVERITY_LOW = 'low'
    SEVERITY_MEDIUM = 'medium'
    SEVERITY_HIGH = 'high'
    SEVERITY_CHOICES = [
        (SEVERITY_LOW, 'Low'),
        (SEVERITY_MEDIUM, 'Medium'),
        (SEVERITY_HIGH, 'High'),
    ]

    CATEGORY_CHOICES = [
        ('irregularity', 'Voting Irregularity'),
        ('fraud', 'Suspected Fraud'),
        ('intimidation', 'Voter Intimidation'),
        ('system-error', 'System Error'),
        ('access-violation', 'Unauthorized Access'),
        ('documentation', 'Documentation Issue'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='whistleblower_reports', null=True, blank=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=64, choices=CATEGORY_CHOICES, default='other')
    severity = models.CharField(max_length=16, choices=SEVERITY_CHOICES, default=SEVERITY_MEDIUM)
    anonymous = models.BooleanField(default=False)
    election_id = models.IntegerField(null=True, blank=True)
    election_name = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Report {self.id} by {self.user} ({self.status})"


def _whistle_upload_to(instance, filename):
    # store under whistleblower/<user_id>/<year>/<month>/<uuid>_<filename>
    from django.utils.timezone import now
    dt = now()
    return f"whistleblower/{instance.report.user.id}/{dt.year}/{dt.month}/{uuid.uuid4().hex}_{filename}"


class ReportAttachment(models.Model):
    report = models.ForeignKey(WhistleblowerReport, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to=_whistle_upload_to)
    original_name = models.CharField(max_length=512)
    content_type = models.CharField(max_length=128, blank=True)
    size = models.BigIntegerField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attachment {self.original_name} for report {self.report_id}"


class AdminInvite(models.Model):
    """One-time invite tokens for creating privileged accounts (admin role).

    Admins can create Invite entries via the admin site and send the token to
    the intended recipient. The registration flow accepts `invite_token` and
    allows role='admin' only when a valid, unused invite exists for the email.
    """
    email = models.EmailField(max_length=254)
    token = models.CharField(max_length=64, unique=True, db_index=True)
    role = models.CharField(max_length=32, default='admin')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_invites')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    used = models.BooleanField(default=False)
    used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Invite {self.token} for {self.email} (used={self.used})"

    def save(self, *args, **kwargs):
        if not self.token:
            # create a short, url-safe token
            self.token = secrets.token_urlsafe(24)
        super().save(*args, **kwargs)



# Hook profile changes to invalidate ABAC cache versioning
from django.db.models.signals import post_save
from django.dispatch import receiver
from abac import policy as abac_policy


@receiver(post_save, sender=Profile)
def _invalidate_abac_on_profile_change(sender, instance, **kwargs):
    try:
        abac_policy.invalidate_profile_cache(instance.user.id)
    except Exception:
        # Non-critical; don't fail saves on cache problems
        pass

class Message(models.Model):
    """
    Message model for admin-to-user communication
    Supports sending to individual users, groups, or all users
    """
    MESSAGE_TYPE_CHOICES = (
        ('info', 'Information'),
        ('warning', 'Warning'),
        ('alert', 'Alert'),
        ('announcement', 'Announcement'),
    )
    
    # Sender (admin)
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='sent_messages'
    )
    
    # Content
    title = models.CharField(max_length=200)
    content = models.TextField()
    message_type = models.CharField(
        max_length=20,
        choices=MESSAGE_TYPE_CHOICES,
        default='info'
    )
    
    # Recipients
    # If recipients is empty, message is for all users
    recipients = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='received_messages',
        blank=True
    )
    send_to_all = models.BooleanField(
        default=False,
        help_text="If checked, message is sent to all users"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['sender', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.title} - by {self.sender.username}"
    
    def get_recipient_count(self):
        """Get count of recipients"""
        if self.send_to_all:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            return User.objects.filter(is_active=True).count()
        return self.recipients.count()
    
    def get_read_count(self):
        """Get count of users who have read this message"""
        return MessageRead.objects.filter(message=self).count()


class MessageRead(models.Model):
    """
    Track which users have read which messages
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='read_messages'
    )
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='read_by'
    )
    read_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'message')
        indexes = [
            models.Index(fields=['user', 'read_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} read {self.message.title}"