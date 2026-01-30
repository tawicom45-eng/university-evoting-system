import uuid
from django.conf import settings
from django.db import models

PORTAL_CHOICES = (('students', 'Students'), ('staff', 'Staff'), ('admin', 'Admin'))
SENDER_CHOICES = (('user', 'User'), ('ai', 'AI'))
TICKET_CAT = (('login', 'Login'), ('otp', 'OTP'), ('eligibility', 'Eligibility'),
              ('voting', 'Voting'), ('bug', 'Bug'), ('other', 'Other'))
TICKET_PRI = (('low', 'Low'), ('medium', 'Medium'), ('high', 'High'))
TICKET_STATUS = (('open', 'Open'), ('in_progress', 'In Progress'), ('resolved', 'Resolved'))
ALERT_SEV = (('low', 'Low'), ('medium', 'Medium'), ('high', 'High'))
ALERT_DET = (('ai', 'AI'), ('rule', 'Rule'))


class AIConversation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    portal = models.CharField(max_length=16, choices=PORTAL_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)


class AIMessage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.CharField(max_length=8, choices=SENDER_CHOICES)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


class SupportTicket(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    portal = models.CharField(max_length=16, choices=PORTAL_CHOICES)
    subject = models.TextField()
    description = models.TextField()
    category = models.CharField(max_length=16, choices=TICKET_CAT, default='other')
    priority = models.CharField(max_length=8, choices=TICKET_PRI, default='medium')
    status = models.CharField(max_length=16, choices=TICKET_STATUS, default='open')
    ai_summary = models.TextField(null=True, blank=True)
    ai_suggested_action = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='resolved_tickets')
    admin_note = models.TextField(null=True, blank=True)


class SecurityAlert(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    severity = models.CharField(max_length=8, choices=ALERT_SEV)
    title = models.TextField()
    description = models.TextField()
    metadata = models.JSONField(default=dict)
    detected_by = models.CharField(max_length=8, choices=ALERT_DET)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='resolved_alerts')
    resolution_note = models.TextField(null=True, blank=True)
