from django.db import models
from django.conf import settings
import uuid


class PasswordResetCode(models.Model):
    """Stores one-time password reset codes for identifiers (email or student id).

    For simplicity codes are 6-digit strings and expire after a short time.
    """
    code = models.CharField(max_length=16)
    identifier = models.CharField(max_length=255, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    used = models.BooleanField(default=False)

    class Meta:
        indexes = [models.Index(fields=['identifier']), models.Index(fields=['code'])]

    def __str__(self):
        return f"ResetCode {self.identifier} (used={self.used})"
