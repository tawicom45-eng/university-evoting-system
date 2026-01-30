"""
URL configuration for template rendering views.
These are separate from API endpoints.
"""
from django.urls import path
from .template_views import (
    # Auth pages
    LoginPageView,
    RegisterPageView,
    PasswordResetPageView,
    VerifyIdentityPageView,
     VerificationCompleteView,
    IPBlockedView,
    # Voting pages
    VotingHomeView,
    ElectionListView,
    VotingBoothView,
    CandidateListView,
    VoteConfirmationView,
    VoteSubmittedView,
    AlreadyVotedView,
    ProfilePageView,
    WhistleblowerView,
    submit_vote,
    election_results,
    # Information pages
    VotingGuidelinesView,
    PrivacyPolicyView,
    TermsConditionsView,
    NoActiveElectionsView,
    ElectionClosedView,
    MaintenanceView,
    # Error pages
    bad_request,
    page_not_found,
    server_error,
    access_denied,
    session_expired,
    # Information pages - about us
    about_us_modern,
    accessibility_statement_modern,
    help_center,
    voting_home,
    election_calendar,
    profile_page,
    vote_verification,
     email_verify_link,
    email_verify_post_page,
    email_verify_consume,
    identity_verify_auto_post,
    identity_verification_complete,
    email_verify_post_consume,
    sms_verification_page,
    sms_send_code,
    sms_verify_code_page,
    sms_verify_code_submit,
    sms_resend_code,
    admin_reports,
    admin_analytics,
    admin_dashboard,
    add_candidate,
    admin_candidate_management,
    candidate_details,
    candidate_delete_confirm,
    # Modern results and sandbox pages
    ResultsExportView,
    ResultsByPositionView,
    SandboxView,
    SessionExpiredView,
    # preview helper (DEBUG only)
    template_preview,
    StaffLoginRedirectView,
     SecurityQuestionsView,
     SecurityQuestionsSubmitView,
     SecurityQuestionsPendingView,
    UploadGovernmentIDView,
    ProcessIDUploadView,
    IDVerificationResultView,
    AccountSuspendedView,
)
from dashboard.admin import admin_dashboard_view
from .views import sso_configure
from .third_party_auth import authenticate_provider, ThirdPartyAuthView
from django.views.generic import TemplateView, RedirectView

app_name = 'accounts'

urlpatterns = [
    # Security & Access Control
    path('ip-blocked/', IPBlockedView.as_view(), name='ip-blocked'),
    
    # Authentication pages
     path('login/', LoginPageView.as_view(extra_context={'forced_role': 'student'}), name='login'),
     path('login/', LoginPageView.as_view(extra_context={'forced_role': 'student'}), name='login-page'),
     path('login/student/', LoginPageView.as_view(extra_context={'forced_role': 'student'}), name='login-student'),
     path('login/staff/', LoginPageView.as_view(extra_context={'forced_role': 'staff'}), name='login-staff'),
     path('login/admin/', LoginPageView.as_view(extra_context={'forced_role': 'admin'}), name='login-admin'),
    path('register/', RegisterPageView.as_view(extra_context={'role': 'student'}), name='register'),
    path('register/', RegisterPageView.as_view(extra_context={'role': 'student'}), name='register-page'),
    path('register/student/', RegisterPageView.as_view(extra_context={'role': 'student'}), name='register-student'),
    path('register/staff/', RegisterPageView.as_view(extra_context={'role': 'staff'}), name='register-staff'),
    path('register/admin/', RegisterPageView.as_view(extra_context={'role': 'admin'}), name='register-admin'),
    path('password-reset/', PasswordResetPageView.as_view(), name='password-reset'),
    path('forget-password/', PasswordResetPageView.as_view(), name='forget-password'),
    path('authenticate/sso/', ThirdPartyAuthView.as_view(), name='authenticate-sso'),
    path('authenticate/<str:provider_id>/', authenticate_provider, name='authenticate-provider'),
    path('verify-identity/', VerifyIdentityPageView.as_view(), name='verify-identity'),
    # Email verification preview routes (fallbacks used by header/footer templates)
    path('verify-email/', TemplateView.as_view(template_name='accounts/email_verification.html'), name='verify-email'),
    path('verify-email/', TemplateView.as_view(template_name='accounts/verification_sent.html'), name='verify_email'),
    
    # Voting pages
    path('voting/', VotingHomeView.as_view(), name='voting-home'),
    path('voting/', VotingHomeView.as_view(), name='voting_home'),
    path('elections/', ElectionListView.as_view(), name='election-list'),
    # Fallback simple template for `election-list` (ensures reverse() works in templates)
    path('elections/simple/', TemplateView.as_view(template_name='accounts/election_list.html'), name='election-list-fallback'),
    path('elections/', ElectionListView.as_view(), name='election_list'),
    path('voting/<int:election_id>/', VotingBoothView.as_view(), name='voting-booth'),
    path('voting/<int:election_id>/', VotingBoothView.as_view(), name='voting_booth'),
    # Legacy/fallback alias requested by users: /voting/booth/<id>/ -> voting booth
    path('voting/booth/<int:election_id>/', VotingBoothView.as_view(), name='voting-booth-alias'),
    path('election/<int:election_id>/candidates/', CandidateListView.as_view(), name='candidate-list'),
    # Alias showing all candidates without needing an election id
    path('candidates/', CandidateListView.as_view(), name='candidate-list-all'),
    path('voting/<int:election_id>/confirm/', VoteConfirmationView.as_view(), name='vote-confirmation'),
    path('voting/<int:election_id>/confirm/', VoteConfirmationView.as_view(), name='vote_confirmation'),
    path('voting/<int:election_id>/submitted/', VoteSubmittedView.as_view(), name='vote-submitted'),
    path('voting/<int:election_id>/submitted/', VoteSubmittedView.as_view(), name='vote_submitted'),
    path('voting/<int:election_id>/already-voted/', AlreadyVotedView.as_view(), name='already-voted'),
    path('voting/<int:election_id>/already-voted/', AlreadyVotedView.as_view(), name='already_voted'),
    path('voting/<int:election_id>/submit/', submit_vote, name='submit-vote'),
    path('voting/<int:election_id>/submit/', submit_vote, name='submit_vote'),
    
    # Information pages
    path('guidelines/', VotingGuidelinesView.as_view(), name='voting-guidelines'),
    path('guidelines/', VotingGuidelinesView.as_view(), name='voting_guidelines'),
    path('privacy/', PrivacyPolicyView.as_view(), name='privacy-policy'),
    path('privacy/', PrivacyPolicyView.as_view(), name='privacy_policy'),
    path('privacy/', PrivacyPolicyView.as_view(), name='privacy'),
    path('terms/', TermsConditionsView.as_view(), name='terms-conditions'),
    path('terms/', TermsConditionsView.as_view(), name='terms_conditions'),
    path('terms/', TermsConditionsView.as_view(), name='terms'),
    path('no-elections/', NoActiveElectionsView.as_view(), name='no-active-elections'),
    path('no-elections/', NoActiveElectionsView.as_view(), name='no_active_elections'),
    path('election/<int:election_id>/closed/', ElectionClosedView.as_view(), name='election-closed'),
    path('election/<int:election_id>/closed/', ElectionClosedView.as_view(), name='election_closed'),
    path('election/<int:election_id>/results/', election_results, name='election-results'),
    path('maintenance/', MaintenanceView.as_view(), name='maintenance'),
    path('profile/', ProfilePageView.as_view(), name='profile'),
    # Whistleblower reporting page (role-protected)
    path('audit/whistleblower/', WhistleblowerView.as_view(), name='whistleblower'),
    
    # Error pages (usually handled by middleware, but available for direct access)
    path('400/', bad_request, name='400'),
    path('403/', access_denied, name='403'),
    path('404/', page_not_found, name='404'),
    path('500/', server_error, name='500'),
    path('session-expired/', session_expired, name='session-expired'),
    
    # About Us pages
    path('about-modern/', about_us_modern, name='about-us-modern'),
    path('accessibility/', accessibility_statement_modern, name='accessibility-statement-modern'),
    
    # Help & Info pages
    path('help/', help_center, name='help-center'),
    path('voting/', voting_home, name='voting-home'),
    path('calendar/', election_calendar, name='election-calendar'),
    path('profile/', profile_page, name='profile'),
    path('vote-verification/', vote_verification, name='vote-verification'),
    
    # Admin pages
     path('admin/dashboard/', admin_dashboard_view, name='admin-dashboard'),
    path('admin/reports/', admin_reports, name='admin-reports'),
    path('admin/analytics/', admin_analytics, name='admin-analytics'),
    path('admin/candidates/', admin_candidate_management, name='admin-candidate-management'),
    path('admin/candidates/<int:candidate_id>/', candidate_details, name='candidate-details'),
    path('admin/candidates/<int:candidate_id>/delete/', candidate_delete_confirm, name='candidate-delete-confirm'),
    path('add-candidate/', add_candidate, name='add-candidate'),
]

# Navigation alias routes to match hardcoded template links
urlpatterns += [
    # Dashboard and election list aliases
    path('dashboard/', RedirectView.as_view(url='/accounts/voting/', permanent=False), name='dashboard-alias'),
    path('election-list/', RedirectView.as_view(url='/accounts/elections/', permanent=False), name='election-list-alias'),
    path('voting_home/', RedirectView.as_view(url='/accounts/voting/', permanent=False), name='voting-home-legacy'),
    path('election_results/', RedirectView.as_view(url='/accounts/results/final/', permanent=False), name='election-results-alias'),

    # Account settings / security aliases
    path('account-settings/', RedirectView.as_view(url='/accounts/profile/settings/', permanent=False), name='account-settings'),
    path('account_settings/', RedirectView.as_view(url='/accounts/profile/settings/', permanent=False), name='account_settings'),
    path('profile-settings/', RedirectView.as_view(url='/accounts/profile/settings/', permanent=False), name='profile-settings'),
    path('settings/', RedirectView.as_view(url='/accounts/profile/settings/', permanent=False), name='settings'),
    path('account-security/', RedirectView.as_view(url='/accounts/profile/security/', permanent=False), name='account-security'),

    # Voting confirmation aliases
    path('vote-confirmed/', TemplateView.as_view(template_name='accounts/vote_submitted.html',
         extra_context={'page_title': 'Vote Confirmed'}), name='vote-confirmed'),
    path('share-results/', RedirectView.as_view(url='/accounts/share/results/', permanent=False), name='share-results-alias'),

    # Verification flows
     path('verification-complete/', VerificationCompleteView.as_view(), name='verification-complete'),
          path('email/verify/', email_verify_link, name='email-verify'),
         path('email/verify/post/', email_verify_post_page, name='email-verify-post'),
         path('email/verify/consume/', email_verify_consume, name='email-verify-consume'),
         path('verify-identity/email/post/', identity_verify_auto_post, name='identity-verify-email-post'),
         path('verify-identity/complete/', identity_verification_complete, name='identity-verify-complete'),
         path('email/verify/post/consume/', email_verify_post_consume, name='email-verify-post-consume'),
    
    # SMS verification flows
    path('verify-phone/', sms_verification_page, name='sms-verify-phone'),
    path('verify-phone/send-code/', sms_send_code, name='sms-send-code'),
    path('verify-phone/code/', sms_verify_code_page, name='sms-verify-code'),
    path('verify-phone/code/submit/', sms_verify_code_submit, name='sms-verify-code-submit'),
    path('verify-phone/resend-code/', sms_resend_code, name='sms-resend-code'),
    
     path('security-questions-verify/', SecurityQuestionsView.as_view(), name='security-questions-verify'),
     path('security-questions-verify/submit/', SecurityQuestionsSubmitView.as_view(), name='security-questions-submit'),
     path('security-questions-verify/pending/', SecurityQuestionsPendingView.as_view(), name='security-questions-pending'),
    
    # Government ID verification flows
    path('upload-government-id/', UploadGovernmentIDView.as_view(), name='upload-government-id'),
    path('process-id-upload/', ProcessIDUploadView.as_view(), name='process-id-upload'),
    path('id-verification-result/', IDVerificationResultView.as_view(), name='id-verification-result'),
    
    # Account suspension
    path('suspended/', AccountSuspendedView.as_view(), name='account-suspended'),
    path('password_reset_confirm/', RedirectView.as_view(url='/accounts/password-reset/confirm/', permanent=False),
         name='password-reset-confirm-legacy'),

    # SSO / third-party auth convenience routes
    path('sso-integration/', TemplateView.as_view(template_name='accounts/sso_integration.html',
         extra_context={'page_title': 'SSO Integration'}), name='sso-integration-alias'),
    path('callback/', TemplateView.as_view(template_name='accounts/sso_integration.html',
         extra_context={'page_title': 'SSO Callback'}), name='sso-callback'),
    path('acs/', TemplateView.as_view(template_name='accounts/sso_integration.html',
         extra_context={'page_title': 'SSO Assertion Consumer'}), name='sso-acs'),

    # Transparency report secondary pages
    path('transparency-report/', TemplateView.as_view(template_name='accounts/transparency_report.html',
         extra_context={'page_title': 'Transparency Report'}), name='transparency-report-short'),
    path('filtered-reports/', TemplateView.as_view(template_name='accounts/filtered_reports.html',
         extra_context={'page_title': 'Filtered Reports'}), name='filtered-reports'),
    path('report-detail/', TemplateView.as_view(template_name='accounts/report_detail.html',
         extra_context={'page_title': 'Report Detail'}), name='report-detail'),
    path('export-complete/', TemplateView.as_view(template_name='accounts/export_complete.html',
         extra_context={'page_title': 'Export Complete'}), name='export-complete'),
    path('export-formats/', TemplateView.as_view(template_name='accounts/export_formats.html',
         extra_context={'page_title': 'Export Formats'}), name='export_formats'),

    # Translation management
    path('translation-editor/<str:language_id>/', TemplateView.as_view(template_name='accounts/translation_management.html',
         extra_context={'page_title': 'Translation Editor'}), name='translation-editor'),
]


# Auto-wired template routes

_extra_template_routes = [
    # Auth extras
    ('forgot-password/', 'accounts/forgot_password.html', 'forgot-password', 'Forgot Password'),
    ('reset-password/', 'accounts/reset_password.html', 'reset-password', 'Reset Password'),
    ('password-reset/done/', 'accounts/password_reset_done.html', 'password-reset-done', 'Reset Email Sent'),
    ('password-reset/confirm/', 'accounts/password_reset_confirm.html', 'password-reset-confirm', 'Set New Password'),
    ('password-reset/complete/', 'accounts/password_reset_complete.html', 'password-reset-complete', 'Password Updated'),
    ('email/verify/', 'accounts/email_verification.html', 'email-verification', 'Verify Your Email'),
    ('email/verify/sent/', 'accounts/verification_sent.html', 'verification-sent', 'Verification Sent'),
    ('email/verify/complete/', 'accounts/verification_complete.html', 'verification-complete', 'Email Verified'),
    ('logout/complete/', 'accounts/logout.html', 'logout-confirm', 'Signed Out'),

    # Voter flow extras
    ('vote/receipt/', 'accounts/vote_receipt.html', 'vote-receipt', 'Vote Receipt'),

    # Candidate pages
    ('candidates/profile/', 'accounts/candidate_profile.html', 'candidate-profile', 'Candidate Profile'),
    ('candidates/results/', 'accounts/candidate_results.html', 'candidate-results', 'Candidate Results'),
    ('candidates/compare/', 'accounts/candidate_compare.html', 'candidate-compare', 'Candidate Compare'),
    ('candidates/endorsements/', 'accounts/candidate_endorsements.html', 'candidate-endorsements', 'Endorsements'),
    ('candidates/platform/', 'accounts/candidate_platform.html', 'candidate-platform', 'Candidate Platform'),
    ('candidates/contact/', 'accounts/candidate_contact.html', 'candidate-contact', 'Contact Candidate'),

    # Info & guidance
    ('faq/', 'accounts/faq.html', 'faq', 'FAQ'),
    ('help/', 'accounts/help_center.html', 'help-center', 'Help Center'),
    ('contact/', 'accounts/contact_us.html', 'contact-us', 'Contact Support'),
    ('contact-support/', 'accounts/contact_support_modern.html', 'contact-support-modern', 'Contact Support Modern'),
    ('about/', 'accounts/about_us.html', 'about-us', 'About'),
    ('calendar/', 'accounts/election_calendar.html', 'election-calendar', 'Election Calendar'),
    ('education/', 'accounts/voter_education.html', 'voter-education', 'Voter Education'),

    # Admin pages
    ('admin/dashboard/', 'accounts/admin_dashboard.html', 'admin-dashboard', 'Admin Dashboard'),
    ('admin/elections/', 'accounts/admin_election_management.html', 'admin-election-management', 'Election Management'),
    ('admin/voters/', 'accounts/admin_voter_management.html', 'admin-voter-management', 'Voter Management'),
    ('admin/results/', 'accounts/admin_results_management.html', 'admin-results-management', 'Results Management'),
    ('admin/audit/', 'accounts/admin_audit_logs.html', 'admin-audit-logs', 'Audit Logs'),
    ('admin/reports/', 'accounts/admin_reports.html', 'admin-reports', 'Reports'),
    ('admin/settings/', 'accounts/admin_settings.html', 'admin-settings', 'Admin Settings'),
    ('admin/analytics/', 'accounts/admin_analytics.html', 'admin-analytics', 'Analytics'),

    # Committee pages
    ('committee/dashboard/', 'accounts/committee_dashboard.html', 'committee-dashboard', 'Committee Dashboard'),
    ('committee/elections/', 'accounts/committee_election_setup.html', 'committee-election-setup', 'Election Setup'),
    ('committee/candidates/', 'accounts/committee_candidate_approval.html', 'committee-candidate-approval', 'Candidate Approval'),
    ('committee/voters/', 'accounts/committee_voter_verification.html', 'committee-voter-verification', 'Voter Verification'),
    ('committee/results/', 'accounts/committee_results_certification.html', 'committee-results-certification', 'Results Certification'),
    ('committee/disputes/', 'accounts/committee_dispute_management.html', 'committee-dispute-management', 'Dispute Management'),
    ('committee/announcements/', 'accounts/committee_announcements.html', 'committee-announcements', 'Announcements'),

    # Results & analytics
    ('results/live/', 'accounts/live_results.html', 'live-results', 'Live Results'),
    ('results/final/', 'accounts/final_results.html', 'final-results', 'Final Results'),
    ('results/position/', 'accounts/results_by_position.html', 'results-by-position', 'Results by Position'),
    ('results/department/', 'accounts/results_by_department.html', 'results-by-department', 'Results by Department'),
    ('results/turnout/', 'accounts/voter_turnout_stats.html', 'voter-turnout-stats', 'Turnout Statistics'),
    ('results/history/', 'accounts/historical_results.html', 'historical-results', 'Historical Results'),
    ('results/export/', 'accounts/results_export.html', 'results-export', 'Results Export'),

    # Shared utilities
    ('notifications/', 'accounts/notifications.html', 'notifications', 'Notifications'),
    ('profile/settings/', 'accounts/profile_settings.html', 'profile-settings', 'Profile Settings'),
    ('profile/security/', 'accounts/account_security.html', 'account-security', 'Account Security'),
    ('profile/export/', 'accounts/data_export.html', 'data-export', 'Data Export'),
    ('search/', 'accounts/search_results.html', 'search-results', 'Search Results'),
    ('cookies/', 'accounts/cookie_policy.html', 'cookie-policy', 'Cookie Policy'),
    ('sitemap/', 'accounts/sitemap.html', 'sitemap', 'Sitemap'),
    ('offline/', 'accounts/offline.html', 'offline', 'Offline Mode'),

    # Reporting & audit
    ('audit/trail/', 'accounts/audit_trail.html', 'audit-trail', 'Audit Trail'),
    ('audit/verify/', 'accounts/vote_verification.html', 'vote-verification', 'Vote Verification'),
    ('audit/discrepancy/', 'accounts/discrepancy_report.html', 'discrepancy-report', 'Discrepancy Report'),
    ('audit/appeal/', 'accounts/appeal_form.html', 'appeal-form', 'Election Appeal'),
    ('audit/complaint/', 'accounts/complaint_form.html', 'complaint-form', 'Complaint Form'),
    ('audit/whistleblower/', 'accounts/whistleblower.html', 'whistleblower', 'Whistleblower'),
    ('audit/transparency/', 'accounts/transparency_report.html', 'transparency-report', 'Transparency Report'),
    ('audit/security/', 'accounts/security_audit.html', 'security-audit', 'Security Audit'),
    ('audit/integrity/', 'accounts/integrity_report.html', 'integrity-report', 'Integrity Report'),

    # Special features
    ('ballot/preview/', 'accounts/ballot_preview.html', 'ballot-preview', 'Ballot Preview'),
    ('voting/history/', 'accounts/voting_history.html', 'voting-history', 'Voting History'),
    ('receipts/', 'accounts/receipts.html', 'receipts', 'My Receipts'),
    ('elections/watch/', 'accounts/election_watch.html', 'election-watch', 'Election Watch'),
    ('forum/', 'accounts/candidate_forum.html', 'candidate-forum', 'Candidate Forum'),
    ('debates/', 'accounts/debate_schedule.html', 'debate-schedule', 'Debate Schedule'),
    ('campaign/finance/', 'accounts/campaign_finance.html', 'campaign-finance', 'Campaign Finance'),
    ('voter/pledge/', 'accounts/voter_pledge.html', 'voter-pledge', 'Voter Pledge'),
    ('share/results/', 'accounts/share_results.html', 'share-results', 'Share Results'),
    ('mobile/voting/', 'accounts/mobile_voting.html', 'mobile-voting', 'Mobile Voting'),
    ('accessible/voting/', 'accounts/accessible_voting.html', 'accessible-voting', 'Accessible Voting'),

    # Mobile-specific
    ('mobile/login/', 'accounts/mobile_login.html', 'mobile-login', 'Mobile Login'),
    ('mobile/booth/', 'accounts/mobile_voting_booth.html', 'mobile-voting-booth', 'Mobile Voting Booth'),
    ('mobile/results/', 'accounts/mobile_results.html', 'mobile-results', 'Mobile Results'),
    ('mobile/profile/', 'accounts/mobile_profile.html', 'mobile-profile', 'Mobile Profile'),

    # Integration
    ('integrations/api/', 'accounts/api_documentation.html', 'api-documentation', 'API Documentation'),
    ('integrations/webhooks/', 'accounts/webhook_setup.html', 'webhook-setup', 'Webhook Setup'),
    ('integrations/sso/', 'accounts/sso_integration.html', 'sso-integration', 'SSO Integration'),
    ('integrations/third-party/', 'accounts/third_party_auth.html', 'third-party-auth', 'Third-Party Auth'),
    ('integrations/export-formats/', 'accounts/export_formats.html', 'export-formats', 'Export Formats'),

    # Language
    ('language/', 'accounts/language_selector.html', 'language-selector', 'Language Selector'),
    ('language/manage/', 'accounts/translation_management.html', 'translation-management', 'Translation Management'),

    # Testing & development
    ('test/ballot/', 'accounts/test_ballot.html', 'test-ballot', 'Test Ballot'),
    ('test/sandbox/', 'accounts/sandbox.html', 'sandbox', 'Sandbox'),
    ('test/debug/', 'accounts/debug_info.html', 'debug-info', 'Debug Info'),
    ('test/performance/', 'accounts/performance_monitor.html', 'performance-monitor', 'Performance Monitor'),

    # Error & status
    ('400-modern/', 'accounts/400_modern.html', '400-modern', 'Bad Request - Modern'),
    ('403-modern/', 'accounts/403_modern.html', '403-modern', 'Access Forbidden - Modern'),
    ('verification-required/', 'accounts/verification_required.html', 'verification-required', 'Verification Required'),
    ('account-suspended/', 'accounts/account_suspended.html', 'account-suspended', 'Account Suspended'),
    ('ip-blocked/', 'accounts/ip_blocked.html', 'ip-blocked', 'IP Blocked'),

    # Email previews (optional)
    ('email/preview/election-reminder/', 'accounts/email/election_reminder.html', 'email-election-reminder', 'Election Reminder'),
    ('email/preview/voting-deadline/', 'accounts/email/voting_deadline.html', 'email-voting-deadline', 'Voting Deadline'),
    ('email/preview/results-announcement/', 'accounts/email/results_announcement.html', 'email-results-announcement', 'Results Announcement'),
    ('email/preview/candidate-approved/', 'accounts/email/candidate_approved.html', 'email-candidate-approved', 'Candidate Approved'),
    ('email/preview/campaign-update/', 'accounts/email/campaign_update.html', 'email-campaign-update', 'Campaign Update'),
    ('email/preview/admin-notification/', 'accounts/email/admin_notification.html', 'email-admin-notification', 'Admin Notification'),
    ('email/preview/committee-alert/', 'accounts/email/committee_alert.html', 'email-committee-alert', 'Committee Alert'),
]

urlpatterns += [
    path(route, TemplateView.as_view(template_name=tmpl, extra_context={'page_title': title}), name=name)
    for route, tmpl, name, title in _extra_template_routes
]

# Alphabetical template previews (catch-all wiring for remaining templates)
_template_preview_routes = [
    ('templates/400/', 'accounts/400.html', 'template-400', '400 Preview'),
    ('templates/403/', 'accounts/403.html', 'template-403', '403 Preview'),
    ('templates/404/', 'accounts/404.html', 'template-404', '404 Preview'),
    ('templates/500/', 'accounts/500.html', 'template-500', '500 Preview'),
    ('templates/access-denied/', 'accounts/access_denied.html', 'template-access-denied', 'Access Denied Preview'),
    ('templates/add-candidate/', 'accounts/add_candidate.html', 'template-add-candidate', 'Add Candidate Preview'),
    ('templates/admin-candidate-management/', 'accounts/admin_candidate_management.html', 'template-admin-candidate-management', 'Admin Candidate Management Preview'),
    ('templates/admin-dashboard-comprehensive/', 'accounts/admin_dashboard_comprehensive.html', 'template-admin-dashboard-comprehensive', 'Admin Dashboard Comprehensive Preview'),
    ('templates/already-voted/', 'accounts/already_voted.html', 'template-already-voted', 'Already Voted Preview'),
    ('templates/breadcrumbs/', 'accounts/breadcrumbs.html', 'template-breadcrumbs', 'Breadcrumbs Preview'),
    ('templates/candidate-delete-confirm/', 'accounts/candidate_delete_confirm.html', 'template-candidate-delete-confirm', 'Candidate Delete Confirm Preview'),
    ('templates/candidate-details/', 'accounts/candidate_details.html', 'template-candidate-details', 'Candidate Details Preview'),
    ('templates/candidate-list/', 'accounts/candidate_list.html', 'template-candidate-list', 'Candidate List Preview'),
    ('templates/confirmation-modal/', 'accounts/confirmation_modal.html', 'template-confirmation-modal', 'Confirmation Modal Preview'),
    ('templates/election-closed/', 'accounts/election_closed.html', 'template-election-closed', 'Election Closed Preview'),
    ('templates/email-preview/', 'accounts/email.html', 'template-email', 'Email Base Preview'),
    ('templates/email/login-credentials/', 'accounts/email/login_credentials.html', 'template-email-login-credentials', 'Email Login Credentials Preview'),
    ('templates/email/password-reset/', 'accounts/email/password_reset.html', 'template-email-password-reset', 'Email Password Reset Preview'),
    ('templates/email/password-reset-email/', 'accounts/email/password_reset_email.html', 'template-email-password-reset-email', 'Email Password Reset Email Preview'),
    ('templates/email/vote-confirmation/', 'accounts/email/vote_confirmation.html', 'template-email-vote-confirmation', 'Email Vote Confirmation Preview'),
    ('templates/email/vote-confirmation-email/', 'accounts/email/vote_confirmation_email.html', 'template-email-vote-confirmation-email', 'Email Vote Confirmation Email Preview'),
    ('templates/email/vote-receipt/', 'accounts/email/vote_receipt.html', 'template-email-vote-receipt', 'Email Vote Receipt Preview'),
    ('templates/footer/', 'accounts/footer.html', 'template-footer', 'Footer Preview'),
    ('templates/forget-password/', 'accounts/forget-password.html', 'template-forget-password', 'Forget Password Preview'),
    ('templates/header/', 'accounts/header.html', 'template-header', 'Header Preview'),
    ('templates/loading-spinner/', 'accounts/loading_spinner.html', 'template-loading-spinner', 'Loading Spinner Preview'),
    ('templates/login/', 'accounts/login.html', 'template-login', 'Login Preview'),
    ('templates/maintenance/', 'accounts/maintenance.html', 'template-maintenance', 'Maintenance Preview'),
    ('templates/messages/', 'accounts/messages.html', 'template-messages', 'Messages Preview'),
    ('templates/no-active-elections/', 'accounts/no_active_elections.html', 'template-no-active-elections', 'No Active Elections Preview'),
    ('templates/pagination/', 'accounts/pagination.html', 'template-pagination', 'Pagination Preview'),
    ('templates/privacy-policy/', 'accounts/privacy_policy.html', 'template-privacy-policy', 'Privacy Policy Preview'),
    ('templates/profile/', 'accounts/profile.html', 'template-profile', 'Profile Preview'),
    ('templates/register/', 'accounts/register.html', 'template-register', 'Register Preview'),
    ('templates/session-expired/', 'accounts/session_expired.html', 'template-session-expired', 'Session Expired Preview'),
    ('templates/sso-configure/', 'accounts/sso_configure.html', 'template-sso-configure', 'SSO Configure Preview'),
    ('templates/terms-conditions/', 'accounts/terms_conditions.html', 'template-terms-conditions', 'Terms & Conditions Preview'),
    ('templates/third-party-auth-mini/', 'accounts/third_party_auth_mini.html', 'template-third-party-auth-mini', 'Third Party Auth Mini Preview'),
    ('templates/univote-base/', 'accounts/univote_base.html', 'template-univote-base', 'Univote Base Preview'),
    ('templates/univote-base-modern/', 'accounts/univote_base_modern.html', 'template-univote-base-modern', 'Univote Base Modern Preview'),
    ('templates/vote-confirmation/', 'accounts/vote_confirmation.html', 'template-vote-confirmation', 'Vote Confirmation Preview'),
    ('templates/voting-booth/', 'accounts/voting_booth.html', 'template-voting-booth', 'Voting Booth Preview'),
    ('templates/voting-guidelines/', 'accounts/voting_guidelines.html', 'template-voting-guidelines', 'Voting Guidelines Preview'),
    ('templates/voting-home/', 'accounts/voting_home.html', 'template-voting-home', 'Voting Home Preview'),
]

urlpatterns += [
    path(route, TemplateView.as_view(template_name=tmpl, extra_context={'page_title': title}), name=name)
    for route, tmpl, name, title in _template_preview_routes
]

# Debug-only template preview endpoint to make any accounts template reachable for verification.
from django.conf import settings
if getattr(settings, 'DEBUG', False):
    urlpatterns.append(path('preview/<path:template>/', template_preview, name='template-preview'))

# Modern results and sandbox pages
urlpatterns += [
    # Results export page
    path('export/', ResultsExportView.as_view(), name='export'),
    path('results-export/', ResultsExportView.as_view(), name='results-export'),
    
    # Results by position page
    path('results/', ResultsByPositionView.as_view(), name='results'),
    path('results-by-position/', ResultsByPositionView.as_view(), name='results-by-position'),
    
    # SSO Integration pages
    path('sso-configure/', sso_configure, name='sso-configure'),
    path('sso-configure/', sso_configure, name='sso_configure'),
    
    # Sandbox testing environment
    path('sandbox/', SandboxView.as_view(), name='sandbox'),
    path('testing/', SandboxView.as_view(), name='testing'),
    
    # Session expiration page
    path('session-expired/', SessionExpiredView.as_view(), name='session-expired'),
    path('session-expired/', SessionExpiredView.as_view(), name='session_expired'),
]
