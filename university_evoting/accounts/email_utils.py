"""
Email utilities for sending transactional emails using the new templates.
"""
from django.core.mail import send_mail, EmailMessage
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.html import strip_tags
import logging

logger = logging.getLogger(__name__)


def send_vote_confirmation_email(voter_email, voter_name, election_title, receipt_number, submission_time):
    """
    Send vote confirmation email after successful vote submission.
    
    Args:
        voter_email: Recipient's email address
        voter_name: Name of the voter
        election_title: Title of the election
        receipt_number: Vote receipt number
        submission_time: Timestamp of vote submission
    """
    try:
        context = {
            'voter_name': voter_name,
            'election_title': election_title,
            'receipt_number': receipt_number,
            'submission_time': submission_time,
            'site_url': settings.SITE_URL,
        }
        
        html_message = render_to_string('accounts/email/vote_confirmation.html', context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=f'✓ Vote Confirmation - {election_title}',
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[voter_email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"Vote confirmation email sent to {voter_email}")
    except Exception as e:
        logger.error(f"Failed to send vote confirmation email to {voter_email}: {str(e)}")
        raise


def send_vote_receipt_email(voter_email, voter_name, election_title, candidates_voted, submission_time):
    """
    Send detailed vote receipt email.
    
    Args:
        voter_email: Recipient's email address
        voter_name: Name of the voter
        election_title: Title of the election
        candidates_voted: List of candidates voted for
        submission_time: Timestamp of vote submission
    """
    try:
        context = {
            'voter_name': voter_name,
            'election_title': election_title,
            'candidates': candidates_voted,
            'submission_time': submission_time,
            'site_url': settings.SITE_URL,
        }
        
        html_message = render_to_string('accounts/email/vote_receipt.html', context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=f'✓ Vote Receipt - {election_title}',
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[voter_email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"Vote receipt email sent to {voter_email}")
    except Exception as e:
        logger.error(f"Failed to send vote receipt email to {voter_email}: {str(e)}")
        raise


def send_login_credentials_email(user_email, username, temporary_password, login_url):
    """
    Send account setup email with login credentials.
    
    Args:
        user_email: User's email address
        username: Username for login
        temporary_password: Temporary password for first login
        login_url: URL to login page
    """
    try:
        context = {
            'username': username,
            'temporary_password': temporary_password,
            'login_url': login_url,
            'site_url': settings.SITE_URL,
        }
        
        html_message = render_to_string('accounts/email/login_credentials.html', context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject='Welcome to University eVoting System - Your Login Credentials',
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"Login credentials email sent to {user_email}")
    except Exception as e:
        logger.error(f"Failed to send login credentials email to {user_email}: {str(e)}")
        raise


def send_password_reset_email(user_email, username, reset_link, expiry_hours=24):
    """
    Send password reset email with reset link.
    
    Args:
        user_email: User's email address
        username: Username
        reset_link: URL to password reset page
        expiry_hours: How many hours the reset link is valid
    """
    try:
        context = {
            'username': username,
            'reset_link': reset_link,
            'expiry_hours': expiry_hours,
            'site_url': settings.SITE_URL,
        }
        
        html_message = render_to_string('accounts/email/password_reset.html', context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject='Password Reset Request - University eVoting System',
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"Password reset email sent to {user_email}")
    except Exception as e:
        logger.error(f"Failed to send password reset email to {user_email}: {str(e)}")
        raise
