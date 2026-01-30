from django.db import models
from django.conf import settings
from elections.models import Election


class Complaint(models.Model):
    APPEAL_TYPES = (
        ('account', 'Account Suspension Appeal'),
        ('eligibility', 'Voting Eligibility Appeal'),
        ('access', 'Access Restriction Appeal'),
        ('verification', 'Verification Issue Appeal'),
        ('other', 'Other'),
    )
    
    CONTACT_METHODS = (
        ('email', 'Email'),
        ('phone', 'Phone'),
        ('both', 'Both Email and Phone'),
    )
    
    STATUS_CHOICES = (
        ('open', 'Open'),
        ('in_review', 'In Review'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    )
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    election = models.ForeignKey(Election, on_delete=models.CASCADE, null=True, blank=True)
    appeal_type = models.CharField(max_length=50, choices=APPEAL_TYPES, null=True, blank=True)
    subject = models.CharField(max_length=255)
    message = models.TextField()
    contact_method = models.CharField(max_length=50, choices=CONTACT_METHODS, default='email')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="open")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Complaint {self.id} - {self.subject} ({self.status})"
    
    class Meta:
        ordering = ['-created_at']
