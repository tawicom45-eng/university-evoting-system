import os
from celery import shared_task
from django.utils import timezone
from django.core.mail import send_mail
from accounts.models import Profile
from audit.models import AuditLog
from elections.models import Election
from voting.models import EncryptedVote
from ai_ops.providers import get_provider


@shared_task(queue="otp")
def send_otp_email(user_id, code):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    try:
        user = User.objects.get(id=user_id)
        send_mail("Your OTP Code", f"Your OTP is {code}", None, [user.email])
    except User.DoesNotExist:
        pass


@shared_task(queue="otp")
def send_otp_sms(phone_number, code):
    # integrate SMS provider here
    return True


@shared_task(queue="notify")
def send_login_notice(user_id, ip):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    try:
        user = User.objects.get(id=user_id)
        send_mail("New login detected", f"Login from {ip}", None, [user.email])
    except Exception:
        pass


@shared_task(queue="maintenance")
def clear_expired_otps():
    # OTPs stored in Redis with TTL — nothing to do if TTLs are correct
    return True


@shared_task(queue="maintenance")
def unlock_account(user_id):
    # Clear lock flag in Redis if used
    return True


@shared_task(queue="maintenance")
def process_suspension_expirations():
    """
    Automatically unsuspend users whose suspension period has expired.
    This task runs every hour to check for and process expired suspensions.
    """
    from accounts.models import Profile
    
    now = timezone.now()
    expired_suspensions = Profile.objects.filter(
        is_suspended=True,
        suspension_until__isnull=False,
        suspension_until__lte=now
    )
    
    count = 0
    for profile in expired_suspensions:
        try:
            profile.unsuspend(reason='Automatic unsuspension - suspension period expired')
            count += 1
        except Exception as e:
            # Log the error but continue processing other suspensions
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f'Error unsuspending user {profile.user.username}: {str(e)}')
    
    return {'unsuspended_count': count}


@shared_task(queue="default")
def log_vote_event(election_id, user_id, position_id, candidate_id, ts):
    AuditLog.objects.create(
        user_id=user_id,
        action="vote.log",
        message=str({"election": election_id, "position": position_id, "candidate": candidate_id, "ts": ts}),
    )


@shared_task(queue="default")
def update_turnout_counter(election_id):
    # placeholder for counter cache; real tally still DB-driven
    return True


@shared_task(queue="notify")
def notify_voting_spike(election_id, count):
    AuditLog.objects.create(
        user=None,
        action="vote.spike",
        message=str({"election": election_id, "count": count}),
    )


@shared_task(queue="low")
def generate_candidate_qr_bulk(election_id):
    # Could regenerate QR images and cache them; skipping heavy implementation here
    return True


@shared_task(queue="low")
def resize_candidate_photo(candidate_id):
    return True


@shared_task(queue="reports")
def compute_results_tally(election_id):
    # read-only aggregation
    return True


@shared_task(queue="reports")
def generate_results_pdf(election_id):
    return True


@shared_task(queue="security")
def run_security_monitor_task(minutes=30):
    from ai_ops.management.commands.run_security_monitor import Command
    Command().handle(minutes=minutes)


@shared_task(queue="ai")
def ai_triage_ticket(ticket_id, subject, description, portal):
    triage = get_provider().triage_ticket(subject, description, portal)
    return triage
