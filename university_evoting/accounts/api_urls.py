"""
API URL Configuration for Email Verification and Export Endpoints
Maps API endpoints to corresponding view functions
"""

from django.urls import path
from . import api_views
from . import api_endpoints

app_name = 'api'

urlpatterns = [
    # ============ Email Verification Endpoints ============
    # POST /api/auth/send-verification/
    # Send initial verification email with 6-digit code
    path(
        'auth/send-verification/',
        api_views.send_verification_email,
        name='send_verification_email'
    ),
    
    # POST /api/auth/verify-email/
    # Verify email with 6-digit code
    path(
        'auth/verify-email/',
        api_views.verify_email,
        name='verify_email'
    ),
    
    # POST /api/auth/resend-verification/
    # Resend verification code (rate limited to 3 per minute)
    path(
        'auth/resend-verification/',
        api_views.resend_verification_code,
        name='resend_verification_code'
    ),
    
    # ============ Export Endpoints ============
    # POST /api/exports/preview/
    # Preview export data without downloading
    path(
        'exports/preview/',
        api_views.preview_export,
        name='preview_export'
    ),
    
    # POST /api/exports/
    # Generate and export data in requested format
    path(
        'exports/',
        api_views.export_data,
        name='export_data'
    ),
    
    # GET /api/exports/download/<filename>/
    # Download previously generated export file
    path(
        'exports/download/<str:filename>/',
        api_views.download_export,
        name='download_export'
    ),
    
    # ============ Results and Analytics Endpoints ============
    # GET /api/election/results/
    # Get election results by position
    path(
        'election/results/',
        api_views.election_results,
        name='election_results'
    ),
    
    # GET /api/election-results-status/
    # Check if election results have been posted
    path(
        'election-results-status/',
        api_views.election_results_status,
        name='election_results_status'
    ),
    
    # GET /api/elections/by-status/
    # Get elections organized by status (active, upcoming, completed)
    path(
        'elections/by-status/',
        api_views.elections_by_status,
        name='elections_by_status'
    ),
    
    # POST /api/subscribe-to-results/
    # Subscribe to election results notifications
    path(
        'subscribe-to-results/',
        api_views.subscribe_to_results,
        name='subscribe_to_results'
    ),
    
    # POST /api/analytics/log/
    # Log user interactions and analytics events
    path(
        'analytics/log/',
        api_views.analytics_log,
        name='analytics_log'
    ),
    
    # POST /api/server/status/
    # Check server status and connectivity
    path(
        'server/status/',
        api_views.server_status,
        name='server_status'
    ),
    
    # ============ Sandbox Testing Endpoints ============
    # POST /api/sandbox/test-endpoint/
    # Test any API endpoint from the sandbox
    path(
        'sandbox/test-endpoint/',
        api_views.test_api_endpoint,
        name='test_api_endpoint'
    ),
    
    # POST /api/sandbox/generate-election/
    # Generate a test election for the sandbox
    path(
        'sandbox/generate-election/',
        api_views.sandbox_generate_election,
        name='sandbox_generate_election'
    ),
    
    # POST /api/sandbox/generate-test-data/
    # Generate test data for various categories
    path(
        'sandbox/generate-test-data/',
        api_views.sandbox_generate_test_data,
        name='sandbox_generate_test_data'
    ),
    
    # ============ Session Management Endpoints ============
    # GET /api/session/expiration-data/
    # Get session expiration information and metadata
    path(
        'session/expiration-data/',
        api_views.session_expiration_data,
        name='session_expiration_data'
    ),
    
    # ============ Share Results Endpoints ============
    # POST /api/share/qrcode/
    # Generate QR code for sharing
    path(
        'share/qrcode/',
        api_views.generate_qrcode,
        name='generate_qrcode'
    ),
    
    # GET/POST /api/share/stats/
    # Get or update share results statistics
    path(
        'share/stats/',
        api_views.share_results_stats,
        name='share_results_stats'
    ),
    
    # ============ Sitemap Endpoints ============
    # GET/POST /api/sitemap/stats/
    # Get or update sitemap statistics
    path(
        'sitemap/stats/',
        api_views.sitemap_stats,
        name='sitemap_stats'
    ),

    # ============ Elections feed for student dashboard ============
    # GET /api/elections/
    path(
        'elections/',
        api_views.elections_summary,
        name='elections_summary'
    ),
    
    # ============ SSO Integration Endpoints ============
    # GET/POST /api/sso/stats/
    # Get or update SSO provider statistics
    path(
        'sso/stats/',
        api_views.sso_stats,
        name='sso_stats'
    ),

    # ============ Profile Endpoints ============
    # GET/POST /api/profile/  (fetch and update current user's profile)
    path(
        'profile/',
        api_views.profile_detail,
        name='profile_detail'
    ),

    # ============ Vote Receipts ============
    # GET /api/vote-receipts/  (list receipts for completed elections)
    path(
        'vote-receipts/',
        api_views.vote_receipts,
        name='vote_receipts'
    ),

    # POST /api/vote/submit/  (lightweight vote submission used by voting_booth)
    path(
        'vote/submit/',
        api_views.vote_submit,
        name='vote_submit'
    ),

    # POST /api/vote/verify/  (verify a vote by receipt id)
    path(
        'vote/verify/',
        api_endpoints.api_vote_verify,
        name='vote_verify'
    ),

    # POST /api/vote/download-proof/  (download receipt PDF via POST)
    path(
        'vote/download-proof/',
        api_endpoints.api_vote_download_proof,
        name='vote_download_proof'
    ),

    # GET /api/results/by-department/
    path(
        'results/by-department/',
        api_views.results_by_department,
        name='results_by_department'
    ),

    # GET /api/transparency/reports/security/
    path(
        'transparency/reports/security/',
        api_views.security_reports,
        name='security_reports'
    ),

    # GET /api/transparency/audit-logs/
    path(
        'transparency/audit-logs/',
        api_views.audit_logs,
        name='audit_logs'
    ),

    # ============ Messages Endpoints ============
    # GET /api/messages/
    # Get all messages for logged-in user
    path(
        'messages/',
        api_views.get_user_messages,
        name='get_user_messages'
    ),

    # POST /api/messages/mark-read/
    # Mark a message as read
    path(
        'messages/mark-read/',
        api_views.mark_message_as_read,
        name='mark_message_as_read'
    ),

    # POST /api/messages/delete/
    # Delete a message
    path(
        'messages/delete/',
        api_views.delete_message,
        name='delete_message'
    ),

    # ============ Password Reset Endpoint ============
    # POST /api/password-reset/
    # Handle password reset via forget-password page
    path(
        'password-reset/',
        api_views.password_reset,
        name='password_reset'
    ),

    # ============ Analytics Endpoint ============
    # POST /api/analytics/log/
    # Log analytics events from frontend
    path(
        'analytics/log/',
        api_views.analytics_log,
        name='analytics_log'
    ),
]
