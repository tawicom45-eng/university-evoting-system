from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
import logging
from .models import SecurityQuestionSubmission
import json
import os

logger = logging.getLogger(__name__)


@receiver(post_save, sender=SecurityQuestionSubmission)
def security_submission_post_save(sender, instance, created, **kwargs):
    """When a submission is approved in the admin, notify the user (email + SMS) and mark profile."""
    try:
        # Only act on status transitions to approved
        if instance.status == SecurityQuestionSubmission.STATUS_APPROVED:
            user = instance.user
            # mark identity verified in profile.attributes if exists
            try:
                profile = user.profile
                attrs = getattr(profile, 'attributes', {}) or {}
                attrs['identity_verified'] = True
                profile.attributes = attrs
                profile.save()
            except Exception:
                logger.exception('Unable to mark profile identity_verified')

            # Send email notification
            try:
                subject = 'Your identity verification has been approved'
                text = f'Hi {user.get_full_name() or user.username},\n\nYour security question submission has been approved by the administrators. You may now access restricted areas.'
                html = f"<p>Hi {user.get_full_name() or user.username},</p><p>Your security question submission has been <strong>approved</strong> by the administrators. You may now access restricted areas.</p>"
                from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com')
                msg = EmailMultiAlternatives(subject, text, from_email, [user.email])
                msg.attach_alternative(html, "text/html")
                msg.send(fail_silently=True)
            except Exception:
                logger.exception('Failed to send approval email')

            # Send SMS notification if phone is available using Twilio (if configured).
            try:
                phone = None
                try:
                    phone = user.profile.attributes.get('phone')
                except Exception:
                    phone = None
                if not phone:
                    try:
                        phone = user.profile.attributes.get('mobile')
                    except Exception:
                        phone = None

                sms_text = f"Your identity verification has been approved. You can now access the system."

                # Africa's Talking configuration (from settings or env)
                at_username = getattr(settings, 'AFRICASTALKING_USERNAME', None) or os.environ.get('AFRICASTALKING_USERNAME')
                at_api_key = getattr(settings, 'AFRICASTALKING_API_KEY', None) or os.environ.get('AFRICASTALKING_API_KEY')

                if phone and at_username and at_api_key:
                    try:
                        # Lazy import to avoid hard dependency at module import time
                        import africastalking
                        africastalking.initialize(username=at_username, api_key=at_api_key)
                        sms = africastalking.SMS

                        # Normalize common Kenyan formats: 0XXXXXXXXX -> +254XXXXXXXXX, 254... -> +254...
                        to_number = phone.strip()
                        if to_number.startswith('0') and len(to_number) == 10:
                            to_number = '+254' + to_number[1:]
                        elif to_number.startswith('254') and len(to_number) >= 11:
                            to_number = '+' + to_number

                        # Africa's Talking accepts a list of recipients
                        response = sms.send(message=sms_text, recipients=[to_number])
                        logger.info('Sent approval SMS to %s via Africa\'s Talking: %s', to_number, response)
                    except Exception:
                        logger.exception('Failed to send SMS via Africa\'s Talking')
                else:
                    if phone:
                        logger.info("Africa's Talking not configured; logging SMS to %s: %s", phone, sms_text)
                    else:
                        logger.info('No phone number for user %s. Skipping SMS notification.', user)
            except Exception:
                logger.exception('Failed to send/log SMS notification')
    except Exception:
        logger.exception('Error in security_submission_post_save signal')
from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.contrib.sessions.models import Session
from django.dispatch import receiver
from django.utils import timezone


@receiver(user_logged_in)
def on_user_logged_in(sender, request, user, **kwargs):
    # Ensure session exists
    if not request.session.session_key:
        request.session.save()

    current_key = request.session.session_key
    # Remove other sessions for this user (enforce single active session)
    try:
        for s in Session.objects.exclude(session_key=current_key):
            try:
                data = s.get_decoded()
                if str(data.get('_auth_user_id')) == str(user.pk):
                    s.delete()
            except Exception:
                continue
    except Exception:
        pass

    # create an AuthSession record for auditing
    try:
        from .models import AuthSession
        device = {'ua': request.META.get('HTTP_USER_AGENT', '')}
        auth = AuthSession.objects.create(user=user, device=device)
        request.session['auth_session_id'] = str(auth.session_id)
        request.session['last_activity'] = int(timezone.now().timestamp())
    except Exception:
        pass


@receiver(user_logged_out)
def on_user_logged_out(sender, request, user, **kwargs):
    # Mark auth session revoked if present
    try:
        from .models import AuthSession
        sid = request.session.get('auth_session_id')
        if sid:
            AuthSession.objects.filter(session_id=sid).update(revoked=True)
    except Exception:
        pass
