from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Election
import logging

logger = logging.getLogger(__name__)


@receiver(pre_save, sender=Election)
def auto_update_election_status(sender, instance, **kwargs):
    """
    Automatically update election status before saving based on current time.
    This ensures the status field is always in sync with the election timing.
    """
    try:
        instance.update_status()
    except Exception as e:
        logger.error(f"Error auto-updating election status for {instance.id}: {str(e)}")


@receiver(post_save, sender=Election)
def log_election_status_change(sender, instance, created, **kwargs):
    """
    Log when elections are created or their status changes.
    """
    try:
        if created:
            logger.info(f"Election '{instance.name}' created with status '{instance.status}'")
        else:
            logger.debug(f"Election '{instance.name}' saved with status '{instance.status}'")
    except Exception as e:
        logger.error(f"Error logging election status for {instance.id}: {str(e)}")
