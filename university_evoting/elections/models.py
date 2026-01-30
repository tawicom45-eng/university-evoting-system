from django.db import models
from django.conf import settings
from django.utils import timezone


class Election(models.Model):
    CATEGORY_CHOICES = (
        ('student_government', 'Student Government'),
        ('academic_council', 'Academic Council'),
        ('departmental', 'Departmental'),
        ('class_representative', 'Class Representative'),
        ('general', 'General'),
    )
    
    STATUS_CHOICES = (
        ('upcoming', 'Upcoming'),
        ('active', 'Active'),
        ('completed', 'Completed'),
    )
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='general')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_published = models.BooleanField(default=False)
    results_posted = models.BooleanField(default=False)
    results_posted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['start_time']
        indexes = [
            models.Index(fields=['status', '-start_time']),
            models.Index(fields=['is_published', 'status']),
        ]

    def __str__(self):
        return self.name
    
    def get_category_display_name(self):
        return dict(self.CATEGORY_CHOICES).get(self.category, 'General')
    
    def get_status_display_formatted(self):
        """Get human-readable status display"""
        return dict(self.STATUS_CHOICES).get(self.status, 'Unknown')
    
    def update_status(self):
        """Automatically update election status based on current time"""
        now = timezone.now()
        old_status = self.status
        
        if now < self.start_time:
            self.status = 'upcoming'
        elif now >= self.start_time and now <= self.end_time:
            self.status = 'active'
        elif now > self.end_time:
            self.status = 'completed'
        
        # Save only if status changed
        if old_status != self.status:
            self.save(update_fields=['status'])
            return True
        return False
    
    def post_results(self):
        """Mark results as posted and record the timestamp"""
        self.results_posted = True
        self.results_posted_at = timezone.now()
        self.save()
        return True
    
    def is_voting_ended(self):
        """Check if the voting period has ended"""
        return timezone.now() > self.end_time
    
    def can_auto_post_results(self):
        """Check if results can be auto-posted (voting ended and not yet posted)"""
        return self.is_voting_ended() and not self.results_posted
    
    def is_active(self):
        """Check if election is currently active"""
        now = timezone.now()
        return self.start_time <= now <= self.end_time
    
    def is_upcoming(self):
        """Check if election is upcoming"""
        return timezone.now() < self.start_time
    
    def is_completed(self):
        """Check if election is completed"""
        return timezone.now() > self.end_time


class Position(models.Model):
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name="positions")
    name = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.name} ({self.election.name})"


import uuid


class Candidate(models.Model):
    position = models.ForeignKey(Position, on_delete=models.CASCADE, related_name="candidates")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=200)
    manifesto = models.FileField(upload_to="manifestos/", null=True, blank=True)
    approved = models.BooleanField(default=False)

    # unique QR slug used to generate QR codes that link to casting endpoint
    qr_slug = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    def __str__(self):
        return f"{self.name} - {self.position.name}"

    def get_qr_endpoint(self):
        """Return the relative endpoint for QR-based casting."""
        return f"/api/voting/qr/{self.qr_slug}/"

    def get_absolute_qr_url(self, site_root: str):
        """Return an absolute URL for the QR which voters can scan."""
        return site_root.rstrip("/") + self.get_qr_endpoint()


# Proxy models for status-scoped views of Election. These do not create new tables
# but provide convenient querysets and admin registration points for filtered
# election sets: active, upcoming, and completed.
class _StatusManager(models.Manager):
    def for_status(self, status_value):
        return super().get_queryset().filter(status=status_value)


class ActiveElectionManager(_StatusManager):
    def get_queryset(self):
        return self.for_status('active')


class UpcomingElectionManager(_StatusManager):
    def get_queryset(self):
        return self.for_status('upcoming')


class CompletedElectionManager(_StatusManager):
    def get_queryset(self):
        # the model uses 'completed' as the choice value (keep compatibility)
        return self.for_status('completed')


class ActiveElection(Election):
    objects = ActiveElectionManager()

    class Meta:
        proxy = True
        verbose_name = 'Active election'
        verbose_name_plural = 'Active elections'


class UpcomingElection(Election):
    objects = UpcomingElectionManager()

    class Meta:
        proxy = True
        verbose_name = 'Upcoming election'
        verbose_name_plural = 'Upcoming elections'


class CompletedElection(Election):
    objects = CompletedElectionManager()

    class Meta:
        proxy = True
        verbose_name = 'Completed election'
        verbose_name_plural = 'Completed elections'
