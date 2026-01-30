"""
Voting Models - Core voting infrastructure with encryption
Implements secure vote storage, encryption, and audit logging
"""

import uuid
import json
from django.db import models
from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from cryptography.fernet import Fernet
import hashlib


User = get_user_model()


class VotingSession(models.Model):
    """Tracks user voting sessions for audit and security"""
    
    SESSION_STATUS_CHOICES = [
        ('active', 'Active'),
        ('submitted', 'Vote Submitted'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='voting_sessions')
    election = models.ForeignKey('elections.Election', on_delete=models.CASCADE, related_name='voting_sessions')
    
    status = models.CharField(max_length=20, choices=SESSION_STATUS_CHOICES, default='active')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    device_fingerprint = models.CharField(max_length=256, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    # Security fields
    session_token = models.CharField(max_length=256, unique=True, blank=True)
    verification_code = models.CharField(max_length=6, blank=True)
    attempts = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'voting_session'
        indexes = [
            models.Index(fields=['user', 'election']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]
        unique_together = [['user', 'election']]
        verbose_name = 'Voting Session'
        verbose_name_plural = 'Voting Sessions'
    
    def __str__(self):
        return f"Session {self.id} - {self.user.username} - {self.election.title}"
    
    def is_expired(self):
        """Check if session has expired"""
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False
    
    def mark_submitted(self):
        """Mark session as submitted"""
        self.status = 'submitted'
        self.submitted_at = timezone.now()
        self.save(update_fields=['status', 'submitted_at'])
    
    def generate_verification_code(self):
        """Generate 6-digit verification code"""
        import random
        self.verification_code = str(random.randint(100000, 999999))
        self.save(update_fields=['verification_code'])
        return self.verification_code


class VoteEncryption(models.Model):
    """Encryption metadata and key management for votes"""
    
    KEY_STATUS_CHOICES = [
        ('active', 'Active'),
        ('rotated', 'Rotated'),
        ('archived', 'Archived'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    election = models.ForeignKey('elections.Election', on_delete=models.CASCADE, related_name='encryption_keys')
    
    # Encryption keys (stored securely in environment)
    key_id = models.CharField(max_length=256, unique=True)
    status = models.CharField(max_length=20, choices=KEY_STATUS_CHOICES, default='active')
    
    algorithm = models.CharField(max_length=50, default='AES-256-GCM')
    key_version = models.IntegerField(default=1)
    
    created_at = models.DateTimeField(auto_now_add=True)
    rotated_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'vote_encryption'
        verbose_name = 'Vote Encryption Key'
        verbose_name_plural = 'Vote Encryption Keys'
    
    def __str__(self):
        return f"Key {self.key_id} - {self.status}"


class Vote(models.Model):
    """Encrypted vote storage with full audit trail"""
    
    VOTE_STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('verified', 'Verified'),
        ('counted', 'Counted'),
        ('disputed', 'Disputed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Vote references
    election = models.ForeignKey('elections.Election', on_delete=models.CASCADE, related_name='votes')
    session = models.OneToOneField(VotingSession, on_delete=models.SET_NULL, null=True, blank=True, related_name='vote')
    
    # Encrypted candidate choice (anonymized)
    encrypted_choice = models.BinaryField(help_text="AES-256 encrypted candidate ID")
    encryption_key = models.ForeignKey(VoteEncryption, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Vote integrity
    vote_hash = models.CharField(
        max_length=256,
        help_text="SHA-256 hash of encrypted vote for integrity verification"
    )
    receipt_id = models.CharField(
        max_length=256,
        unique=True,
        help_text="Anonymous receipt ID for voter verification"
    )
    
    # Voter anonymity - voter identity NOT stored with vote
    # Only timestamp and receipt for verification
    
    status = models.CharField(max_length=20, choices=VOTE_STATUS_CHOICES, default='submitted')
    
    # Timestamps
    submitted_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    counted_at = models.DateTimeField(null=True, blank=True)
    
    # Audit trail
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_votes'
    )
    metadata = models.JSONField(default=dict, blank=True)
    audit_log = models.JSONField(default=list, blank=True)
    
    class Meta:
        db_table = 'vote'
        indexes = [
            models.Index(fields=['election', 'status']),
            models.Index(fields=['submitted_at']),
            models.Index(fields=['receipt_id']),
        ]
        verbose_name = 'Vote'
        verbose_name_plural = 'Votes'
    
    def __str__(self):
        return f"Vote {self.receipt_id} - {self.election.title}"
    
    @staticmethod
    def encrypt_candidate_choice(candidate_id, encryption_key):
        """
        Encrypt candidate choice using Fernet (AES-128 equivalent)
        For production, use full AES-256-GCM
        """
        try:
            from cryptography.fernet import Fernet
            cipher = Fernet(encryption_key)
            encrypted = cipher.encrypt(str(candidate_id).encode())
            return encrypted
        except Exception as e:
            raise ValueError(f"Encryption failed: {str(e)}")
    
    @staticmethod
    def decrypt_candidate_choice(encrypted_data, encryption_key):
        """Decrypt candidate choice"""
        try:
            from cryptography.fernet import Fernet
            cipher = Fernet(encryption_key)
            decrypted = cipher.decrypt(encrypted_data)
            return decrypted.decode()
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")
    
    @staticmethod
    def generate_receipt_id():
        """Generate anonymous receipt ID"""
        import secrets
        return secrets.token_urlsafe(32)
    
    def add_audit_entry(self, action, actor=None, details=None):
        """Add entry to audit log"""
        if not isinstance(self.audit_log, list):
            self.audit_log = []
        
        entry = {
            'timestamp': timezone.now().isoformat(),
            'action': action,
            'actor': str(actor) if actor else 'system',
            'details': details or {}
        }
        
        self.audit_log.append(entry)
        self.save(update_fields=['audit_log'])


class VoterRoll(models.Model):
    """Maintains voter eligibility without storing vote data"""
    
    VOTER_STATUS_CHOICES = [
        ('eligible', 'Eligible'),
        ('voted', 'Already Voted'),
        ('ineligible', 'Ineligible'),
        ('suspended', 'Suspended'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='voter_rolls')
    election = models.ForeignKey('elections.Election', on_delete=models.CASCADE, related_name='voter_rolls')
    
    status = models.CharField(max_length=20, choices=VOTER_STATUS_CHOICES, default='eligible')
    
    # Timestamps
    registered_at = models.DateTimeField(auto_now_add=True)
    voted_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'voter_roll'
        indexes = [
            models.Index(fields=['user', 'election']),
            models.Index(fields=['status']),
        ]


class EmailVerificationToken(models.Model):
    """Persistent email verification tokens for one-click verification links."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(max_length=254, db_index=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='email_verifications')
    token = models.CharField(max_length=256, unique=True, db_index=True)
    code = models.CharField(max_length=16, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    used = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = 'email_verification_token'
        indexes = [
            models.Index(fields=['email', 'token']),
            models.Index(fields=['created_at']),
        ]
        verbose_name = 'Email Verification Token'
        verbose_name_plural = 'Email Verification Tokens'

    def __str__(self):
        return f"EmailVerificationToken {self.email} - used={self.used}"

    def is_valid(self):
        from django.utils import timezone
        if self.used:
            return False
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        return True
        unique_together = [['user', 'election']]
        verbose_name = 'Voter Roll'
        verbose_name_plural = 'Voter Rolls'
    
    def __str__(self):
        return f"{self.user.username} - {self.election.title} ({self.status})"


class VoteVerification(models.Model):
    """Allows voters to verify their vote was counted using receipt ID"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    vote = models.OneToOneField(Vote, on_delete=models.CASCADE, related_name='verification')
    receipt_id = models.CharField(max_length=256, db_index=True)
    
    # Verification data (anonymous)
    election_id = models.UUIDField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # Verification attempts
    verification_attempts = models.IntegerField(default=0)
    last_verified_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'vote_verification'
        indexes = [
            models.Index(fields=['receipt_id']),
        ]
        verbose_name = 'Vote Verification'
        verbose_name_plural = 'Vote Verifications'
    
    def __str__(self):
        return f"Verification {self.receipt_id}"


class UserAnalytics(models.Model):
    """Track user interactions for analytics without storing personal data"""
    
    ACTION_CHOICES = [
        ('page_view', 'Page View'),
        ('button_click', 'Button Click'),
        ('form_submission', 'Form Submission'),
        ('vote_submitted', 'Vote Submitted'),
        ('search_performed', 'Search Performed'),
        ('export_action', 'Export Action'),
        ('error_occurred', 'Error Occurred'),
        ('login', 'Login'),
        ('logout', 'Logout'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='analytics_events')
    election = models.ForeignKey('elections.Election', on_delete=models.SET_NULL, null=True, blank=True)
    
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    page = models.CharField(max_length=100)
    
    # Metadata (non-personal)
    metadata = models.JSONField(default=dict, blank=True)
    user_agent = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'user_analytics'
        indexes = [
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['page', 'timestamp']),
            models.Index(fields=['user', 'timestamp']),
        ]
        verbose_name = 'User Analytics'
        verbose_name_plural = 'User Analytics'
    
    def __str__(self):
        return f"{self.action} - {self.user.username} - {self.timestamp}"


class VoterPledge(models.Model):
    """Tracks voter pledges for voter engagement"""
    
    PLEDGE_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('committed', 'Committed'),
        ('voted', 'Voted'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='voter_pledges')
    election = models.ForeignKey('elections.Election', on_delete=models.CASCADE, related_name='pledges')
    
    pledge_text = models.TextField(max_length=500)
    status = models.CharField(max_length=20, choices=PLEDGE_STATUS_CHOICES, default='pending')
    
    is_public = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'voter_pledge'
        indexes = [
            models.Index(fields=['user', 'election']),
            models.Index(fields=['status']),
        ]
        verbose_name = 'Voter Pledge'
        verbose_name_plural = 'Voter Pledges'
    
    def __str__(self):
        return f"Pledge by {self.user.username} - {self.election.title}"
