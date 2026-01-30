"""
Email Configuration and Templates for University eVoting System
Handles: Vote confirmations, notifications, alerts, PDF attachments
"""

# settings/email_config.py

import os
from pathlib import Path

# ============================================================================
# EMAIL BACKEND CONFIGURATION
# ============================================================================

# Primary Email Backend - SMTP
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

# SMTP Server Settings
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 587))
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True') == 'True'
EMAIL_USE_SSL = os.getenv('EMAIL_USE_SSL', 'False') == 'True'

# Fallback: File-based backend for development
if os.getenv('DEBUG', 'False') == 'True':
    EMAIL_BACKEND = 'django.core.mail.backends.filebased.EmailBackend'
    EMAIL_FILE_PATH = os.path.join(BASE_DIR, 'sent_emails')

# Default From Address
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'noreply@university.edu')
SERVER_EMAIL = os.getenv('SERVER_EMAIL', 'admin@university.edu')

# Email Retry Configuration
EMAIL_TIMEOUT = 10  # seconds


# ============================================================================
# EMAIL TEMPLATES
# ============================================================================

EMAIL_TEMPLATES = {
    'vote_confirmation': {
        'subject': 'Vote Confirmation — {election_title}',
        'template_txt': 'accounts/emails/vote_confirmation.txt',
        'template_html': 'accounts/emails/vote_confirmation.html',
    },
    'voting_reminder': {
        'subject': 'Voting Reminder — {election_title}',
        'template_txt': 'accounts/emails/voting_reminder.txt',
        'template_html': 'accounts/emails/voting_reminder.html',
    },
    'results_notification': {
        'subject': 'Election Results — {election_title}',
        'template_txt': 'accounts/emails/results_notification.txt',
        'template_html': 'accounts/emails/results_notification.html',
    },
    'security_alert': {
        'subject': 'Security Alert — eVoting System',
        'template_txt': 'accounts/emails/security_alert.txt',
        'template_html': 'accounts/emails/security_alert.html',
    },
    'password_reset': {
        'subject': 'Password Reset — University eVoting',
        'template_txt': 'accounts/emails/password_reset.txt',
        'template_html': 'accounts/emails/password_reset.html',
    },
}


# ============================================================================
# EMAIL NOTIFICATION SERVICE
# ============================================================================

class EmailNotificationService:
    """Service for sending emails with templates and attachments"""
    
    @staticmethod
    def send_vote_confirmation(user, election, receipt_id):
        """Send vote confirmation email"""
        from django.core.mail import EmailMultiAlternatives
        from django.template.loader import render_to_string
        
        context = {
            'user_name': user.get_full_name() or user.username,
            'election_title': election.title,
            'receipt_id': receipt_id,
            'timestamp': timezone.now(),
            'verification_url': f'{settings.SITE_URL}/accounts/verify-vote/',
            'support_email': settings.DEFAULT_FROM_EMAIL,
        }
        
        template_config = EMAIL_TEMPLATES['vote_confirmation']
        subject = template_config['subject'].format(election_title=election.title)
        
        text_content = render_to_string(template_config['template_txt'], context)
        html_content = render_to_string(template_config['template_html'], context)
        
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [user.email]
        )
        msg.attach_alternative(html_content, 'text/html')
        
        return msg.send()
    
    @staticmethod
    def send_voting_reminder(user, election, hours_remaining):
        """Send voting reminder email"""
        from django.core.mail import EmailMultiAlternatives
        from django.template.loader import render_to_string
        
        context = {
            'user_name': user.get_full_name() or user.username,
            'election_title': election.title,
            'hours_remaining': hours_remaining,
            'voting_url': f'{settings.SITE_URL}/accounts/voting-booth/{election.id}/',
            'support_email': settings.DEFAULT_FROM_EMAIL,
        }
        
        template_config = EMAIL_TEMPLATES['voting_reminder']
        subject = template_config['subject'].format(election_title=election.title)
        
        text_content = render_to_string(template_config['template_txt'], context)
        html_content = render_to_string(template_config['template_html'], context)
        
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [user.email]
        )
        msg.attach_alternative(html_content, 'text/html')
        
        return msg.send()
    
    @staticmethod
    def send_results_notification(user, election, results_url):
        """Send election results notification"""
        from django.core.mail import EmailMultiAlternatives
        from django.template.loader import render_to_string
        
        context = {
            'user_name': user.get_full_name() or user.username,
            'election_title': election.title,
            'results_url': results_url,
            'support_email': settings.DEFAULT_FROM_EMAIL,
        }
        
        template_config = EMAIL_TEMPLATES['results_notification']
        subject = template_config['subject'].format(election_title=election.title)
        
        text_content = render_to_string(template_config['template_txt'], context)
        html_content = render_to_string(template_config['template_html'], context)
        
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [user.email]
        )
        msg.attach_alternative(html_content, 'text/html')
        
        return msg.send()
    
    @staticmethod
    def send_security_alert(admin_user, alert_message, affected_users=None):
        """Send security alert to administrators"""
        from django.core.mail import EmailMultiAlternatives
        from django.template.loader import render_to_string
        
        context = {
            'admin_name': admin_user.get_full_name() or admin_user.username,
            'alert_message': alert_message,
            'timestamp': timezone.now(),
            'affected_users': affected_users or [],
        }
        
        template_config = EMAIL_TEMPLATES['security_alert']
        subject = template_config['subject']
        
        text_content = render_to_string(template_config['template_txt'], context)
        html_content = render_to_string(template_config['template_html'], context)
        
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [admin_user.email]
        )
        msg.attach_alternative(html_content, 'text/html')
        
        return msg.send()


# ============================================================================
# EMAIL TEMPLATE FILES (Create these in templates/accounts/emails/)
# ============================================================================

# vote_confirmation.txt
"""
Dear {{ user_name }},

Your vote for {{ election_title }} has been successfully submitted!

Receipt ID: {{ receipt_id }}
Submitted: {{ timestamp|date:"F d, Y g:i A" }}

IMPORTANT: This receipt does not contain information about your vote choice. 
Your vote remains anonymous and confidential.

To verify your vote was counted, visit:
{{ verification_url }}

Support: {{ support_email }}

---
University eVoting System
"""

# vote_confirmation.html
"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .container { max-width: 600px; margin: 0 auto; padding: 20px; }
        .header { background: linear-gradient(135deg, #00b359 0%, #009d4d 100%); color: white; padding: 20px; border-radius: 8px; text-align: center; }
        .content { background: #f5f7fa; padding: 20px; margin: 20px 0; border-radius: 8px; }
        .receipt { background: white; padding: 15px; border-left: 4px solid #00b359; margin: 15px 0; }
        .receipt-item { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #e2e8f0; }
        .footer { font-size: 12px; color: #64748b; text-align: center; margin-top: 20px; }
        .button { background: #00b359; color: white; padding: 12px 20px; border-radius: 6px; text-decoration: none; display: inline-block; margin: 10px 0; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>Vote Submitted Successfully</h2>
        </div>
        
        <div class="content">
            <p>Dear {{ user_name }},</p>
            
            <p>Your vote for <strong>{{ election_title }}</strong> has been successfully submitted!</p>
            
            <div class="receipt">
                <div class="receipt-item">
                    <span><strong>Receipt ID:</strong></span>
                    <span>{{ receipt_id }}</span>
                </div>
                <div class="receipt-item">
                    <span><strong>Submitted:</strong></span>
                    <span>{{ timestamp|date:"F d, Y g:i A" }}</span>
                </div>
            </div>
            
            <p><strong>Important:</strong> This receipt does not contain information about your vote choice. Your vote remains anonymous and confidential.</p>
            
            <p>To verify that your vote was counted, use your receipt ID here:</p>
            
            <a href="{{ verification_url }}" class="button">Verify Your Vote</a>
            
            <p style="margin-top: 20px; font-size: 14px;">If you have any questions, contact us at <strong>{{ support_email }}</strong></p>
        </div>
        
        <div class="footer">
            <p>© 2026 University eVoting System. All rights reserved.</p>
        </div>
    </div>
</body>
</html>
"""
