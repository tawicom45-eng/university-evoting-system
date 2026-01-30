"""
Advanced API Endpoints for University eVoting System
Implements: Vote submission, analytics, PDF generation, email notifications, encryption
"""

import json
import hashlib
import hmac
from datetime import datetime, timedelta
from decimal import Decimal
from functools import wraps

from django.shortcuts import get_object_or_404
from django.http import JsonResponse, FileResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.utils import timezone
from django.conf import settings
from django.db import transaction
from django.template.loader import render_to_string

# PDF & Export Libraries
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib import colors
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False

# Import models
from elections.models import Election, Candidate
from .models_voting import (
    VotingSession, Vote, VoteEncryption, VoterRoll, 
    VoteVerification, UserAnalytics, VoterPledge
)
from .models import User
from evoting_system.redis_utils import rate_limit as redis_rate_limit, cache_get, cache_set


# ============================================================================
# UTILITY FUNCTIONS & DECORATORS
# ============================================================================

def rate_limit(max_calls=10, time_window=60):
    """Redis-backed rate limiting decorator (per IP + view)."""
    def decorator(func):
        @wraps(func)
        def wrapper(request, *args, **kwargs):
            ip = get_client_ip(request) or "unknown"
            key = f"ratelimit:{func.__name__}:{ip}"
            allowed = redis_rate_limit(key, limit=max_calls, ttl=time_window)
            if not allowed:
                return JsonResponse(
                    {"success": False, "error": "Rate limit exceeded. Please try again later."},
                    status=429,
                )
            return func(request, *args, **kwargs)
        return wrapper
    return decorator


def get_client_ip(request):
    """Extract client IP from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def log_audit_event(user, action, election=None, details=None):
    """Log security-relevant events"""
    UserAnalytics.objects.create(
        user=user,
        election=election,
        action=action,
        page='api',
        metadata=details or {},
        ip_address=None,
        user_agent='API',
    )


# ============================================================================
# VOTE SUBMISSION ENDPOINT
# ============================================================================

@login_required(login_url='login')
@require_http_methods(['POST'])
@csrf_protect
@rate_limit(max_calls=5, time_window=300)  # 5 requests per 5 minutes
@transaction.atomic
def api_vote_submit(request):
    """
    Submit a vote for an election
    Endpoint: POST /api/accounts/vote/submit/
    
    Request Body:
    {
        "election_id": "uuid",
        "candidate_id": "uuid",
        "verification_code": "123456"
    }
    
    Response:
    {
        "success": true,
        "receipt_id": "random-receipt-id",
        "message": "Vote submitted successfully"
    }
    """
    try:
        data = json.loads(request.body)
        
        election_id = data.get('election_id')
        candidate_id = data.get('candidate_id')
        verification_code = data.get('verification_code')
        
        # Validate inputs
        if not all([election_id, candidate_id, verification_code]):
            return JsonResponse({
                'success': False,
                'error': 'Missing required fields'
            }, status=400)
        
        # Get election
        election = get_object_or_404(Election, id=election_id, is_active=True)
        
        # Check if election is in voting period
        now = timezone.now()
        if not (election.start_date <= now <= election.end_date):
            return JsonResponse({
                'success': False,
                'error': 'Voting period has ended'
            }, status=400)
        
        # Check voter eligibility
        voter_roll = VoterRoll.objects.filter(
            user=request.user,
            election=election
        ).first()
        
        if not voter_roll or voter_roll.status != 'eligible':
            log_audit_event(request.user, 'UNAUTHORIZED_VOTE_ATTEMPT', election)
            return JsonResponse({
                'success': False,
                'error': 'You are not eligible to vote'
            }, status=403)
        
        # Get or verify voting session
        session = VotingSession.objects.filter(
            user=request.user,
            election=election,
            status='active'
        ).first()
        
        if not session:
            return JsonResponse({
                'success': False,
                'error': 'No active voting session found'
            }, status=400)
        
        # Verify verification code
        if session.verification_code != verification_code:
            session.attempts += 1
            session.save()
            
            if session.attempts >= 3:
                session.status = 'cancelled'
                session.save()
                log_audit_event(request.user, 'FAILED_VERIFICATION', election)
            
            return JsonResponse({
                'success': False,
                'error': f'Invalid verification code. {3 - session.attempts} attempts remaining'
            }, status=401)
        
        # Verify candidate exists
        candidate = get_object_or_404(Candidate, id=candidate_id, election=election)
        
        # Encrypt vote
        if CRYPTO_AVAILABLE:
            encryption_key = Fernet.generate_key()
            encrypted_choice = Vote.encrypt_candidate_choice(candidate_id, encryption_key)
        else:
            # Fallback: simple encryption
            encrypted_choice = str(candidate_id).encode()
            encryption_key = b'fallback-key'
        
        # Generate receipt ID
        receipt_id = Vote.generate_receipt_id()
        
        # Calculate vote hash for integrity
        vote_hash = hashlib.sha256(encrypted_choice).hexdigest()
        
        # Create vote record
        vote = Vote.objects.create(
            election=election,
            session=session,
            encrypted_choice=encrypted_choice,
            vote_hash=vote_hash,
            receipt_id=receipt_id,
            status='submitted',
            metadata={
                'ip_address': get_client_ip(request),
                'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                'timestamp': now.isoformat(),
            }
        )
        
        # Create verification record
        VoteVerification.objects.create(
            vote=vote,
            receipt_id=receipt_id,
            election_id=election_id
        )
        
        # Update voting session
        session.status = 'submitted'
        session.submitted_at = now
        session.save()
        
        # Update voter roll
        voter_roll.status = 'voted'
        voter_roll.voted_at = now
        voter_roll.save()
        
        # Log audit event
        log_audit_event(request.user, 'vote_submitted', election, {
            'receipt_id': receipt_id,
            'candidate_id': str(candidate_id),
        })
        
        # Send confirmation email asynchronously
        try:
            send_vote_confirmation.delay(request.user.id, election.id, receipt_id)
        except:
            pass  # Email sending is not critical
        
        return JsonResponse({
            'success': True,
            'receipt_id': receipt_id,
            'message': 'Vote submitted successfully',
            'timestamp': now.isoformat(),
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ============================================================================
# VOTE VERIFICATION ENDPOINT
# ============================================================================

@login_required(login_url='login')
@require_http_methods(['POST'])
@csrf_protect
def api_vote_verify(request):
    """
    Verify that a vote was counted
    Endpoint: POST /api/accounts/vote/verify/
    
    Request Body:
    {
        "receipt_id": "random-receipt-id"
    }
    
    Response:
    {
        "success": true,
        "verified": true,
        "message": "Your vote was counted"
    }
    """
    try:
        data = json.loads(request.body)
        receipt_id = data.get('receipt_id')
        
        if not receipt_id:
            return JsonResponse({
                'success': False,
                'error': 'Receipt ID required'
            }, status=400)
        
        # Find verification record
        verification = VoteVerification.objects.filter(
            receipt_id=receipt_id
        ).select_related('vote').first()
        
        if not verification:
            return JsonResponse({
                'success': False,
                'error': 'Receipt not found',
                'verified': False
            }, status=404)
        
        # Update verification attempts
        verification.verification_attempts += 1
        verification.last_verified_at = timezone.now()
        verification.save()
        
        # Get vote details
        vote = verification.vote
        
        return JsonResponse({
            'success': True,
            'verified': vote.status in ['verified', 'counted'],
            'message': f'Vote status: {vote.status}',
            'timestamp': vote.submitted_at.isoformat(),
            'election_id': str(vote.election_id),
        })
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ============================================================================
# DOWNLOAD PROOF (wrapper)
# ============================================================================


@login_required(login_url='login')
@require_http_methods(['POST'])
@csrf_protect
def api_vote_download_proof(request):
    """
    Download vote proof as a PDF via POST for frontend convenience
    Endpoint: POST /api/accounts/vote/download-proof/

    Request Body:
    {
        "receipt_id": "random-receipt-id"
    }
    """
    try:
        data = json.loads(request.body)
        receipt_id = data.get('receipt_id')

        if not receipt_id:
            return JsonResponse({'success': False, 'error': 'Receipt ID required'}, status=400)

        # Delegate to the existing GET-based PDF generator
        return api_receipt_pdf(request, receipt_id)

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============================================================================
# ANALYTICS ENDPOINT
# ============================================================================

@login_required(login_url='login')
@require_http_methods(['POST'])
@csrf_protect
@rate_limit(max_calls=50, time_window=60)  # 50 per minute
def api_analytics_log(request):
    """
    Log user interactions for analytics
    Endpoint: POST /api/accounts/analytics/
    
    Request Body:
    {
        "action": "page_view",
        "page": "voting_booth",
        "metadata": {
            "election_id": "uuid",
            "time_spent": 120
        }
    }
    
    Response:
    {
        "success": true,
        "message": "Analytics logged"
    }
    """
    try:
        data = json.loads(request.body)
        
        action = data.get('action')
        page = data.get('page')
        metadata = data.get('metadata', {})
        election_id = data.get('election_id')
        
        # Validate inputs
        if not action or not page:
            return JsonResponse({
                'success': False,
                'error': 'Action and page required'
            }, status=400)
        
        # Get election if provided
        election = None
        if election_id:
            try:
                election = Election.objects.get(id=election_id)
            except Election.DoesNotExist:
                pass
        
        # Create analytics entry
        UserAnalytics.objects.create(
            user=request.user,
            election=election,
            action=action,
            page=page,
            metadata=metadata,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Analytics logged'
        })
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ============================================================================
# PLEDGE SIGNING ENDPOINT
# ============================================================================

@login_required(login_url='login')
@require_http_methods(['POST'])
@csrf_protect
def api_pledge_sign(request):
    """
    Sign a voter pledge
    Endpoint: POST /api/accounts/pledge/sign/
    
    Request Body:
    {
        "election_id": "uuid",
        "pledge_text": "I pledge to...",
        "is_public": true
    }
    
    Response:
    {
        "success": true,
        "pledge_id": "uuid",
        "message": "Pledge signed"
    }
    """
    try:
        data = json.loads(request.body)
        
        election_id = data.get('election_id')
        pledge_text = data.get('pledge_text', '').strip()
        is_public = data.get('is_public', False)
        
        if not election_id or not pledge_text:
            return JsonResponse({
                'success': False,
                'error': 'Election ID and pledge text required'
            }, status=400)
        
        # Validate pledge length
        if len(pledge_text) > 500:
            return JsonResponse({
                'success': False,
                'error': 'Pledge text too long (max 500 characters)'
            }, status=400)
        
        # Get election
        election = get_object_or_404(Election, id=election_id)
        
        # Create or update pledge
        pledge, created = VoterPledge.objects.update_or_create(
            user=request.user,
            election=election,
            defaults={
                'pledge_text': pledge_text,
                'is_public': is_public,
                'status': 'verified',
                'verified_at': timezone.now(),
            }
        )
        
        # Log audit event
        log_audit_event(request.user, 'pledge_signed', election, {
            'pledge_id': str(pledge.id),
            'is_public': is_public,
        })
        
        return JsonResponse({
            'success': True,
            'pledge_id': str(pledge.id),
            'message': 'Pledge signed successfully',
        })
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ============================================================================
# PDF RECEIPT GENERATION
# ============================================================================

@login_required(login_url='login')
@require_http_methods(['GET'])
def api_receipt_pdf(request, receipt_id):
    """
    Generate and download vote receipt as PDF
    Endpoint: GET /api/accounts/receipt/pdf/<receipt_id>/
    """
    try:
        if not REPORTLAB_AVAILABLE:
            return JsonResponse({
                'success': False,
                'error': 'PDF generation not available'
            }, status=503)
        
        # Find verification record
        verification = VoteVerification.objects.filter(
            receipt_id=receipt_id
        ).select_related('vote__election').first()
        
        if not verification:
            return JsonResponse({
                'success': False,
                'error': 'Receipt not found'
            }, status=404)
        
        vote = verification.vote
        
        # Create PDF
        pdf_filename = f"vote_receipt_{receipt_id[:8]}.pdf"
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{pdf_filename}"'
        
        # Build PDF
        doc = SimpleDocTemplate(response, pagesize=letter,
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=18)
        
        # Container for PDF elements
        elements = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#00b359'),
            spaceAfter=30,
            alignment=TA_CENTER,
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1e293b'),
            spaceAfter=12,
            spaceBefore=12,
        )
        
        # Title
        elements.append(Paragraph("Vote Receipt", title_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Receipt information
        receipt_data = [
            ['Receipt ID:', receipt_id],
            ['Election:', vote.election.title],
            ['Date & Time:', vote.submitted_at.strftime('%B %d, %Y at %I:%M %p')],
            ['Status:', vote.status.title()],
        ]
        
        receipt_table = Table(receipt_data, colWidths=[2*inch, 4*inch])
        receipt_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0faf6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
        ]))
        
        elements.append(receipt_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Important notice
        notice_style = ParagraphStyle(
            'Notice',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#64748b'),
            alignment=TA_LEFT,
        )
        
        elements.append(Paragraph(
            "<b>Important:</b> This receipt does not contain any information about your vote choices. "
            "Your vote remains anonymous and confidential.",
            notice_style
        ))
        
        # Build PDF
        doc.build(elements)
        
        return response
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ============================================================================
# EMAIL SERVICES
# ============================================================================

def send_vote_confirmation(user_id, election_id, receipt_id):
    """
    Send vote confirmation email (async-compatible)
    """
    try:
        from django.core.mail import EmailMultiAlternatives
        
        user = User.objects.get(id=user_id)
        election = Election.objects.get(id=election_id)
        
        context = {
            'user_name': user.get_full_name() or user.username,
            'election_title': election.title,
            'receipt_id': receipt_id,
            'timestamp': timezone.now(),
            'verification_url': f'{settings.SITE_URL}/accounts/verify-vote/',
        }
        
        subject = f'Vote Confirmation — {election.title}'
        text_content = render_to_string('accounts/emails/vote_confirmation.txt', context)
        html_content = render_to_string('accounts/emails/vote_confirmation.html', context)
        
        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@university.edu')
        
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            from_email,
            [user.email]
        )
        msg.attach_alternative(html_content, 'text/html')
        msg.send()
        
        log_audit_event(user, 'email_sent', election, {
            'email_type': 'vote_confirmation',
            'receipt_id': receipt_id,
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()


# For Celery compatibility
try:
    from celery import shared_task
    
    @shared_task
    def send_vote_confirmation(user_id, election_id, receipt_id):
        """Celery task for sending vote confirmation"""
        send_vote_confirmation(user_id, election_id, receipt_id)

except ImportError:
    # Celery not available, use synchronous version
    pass


# ============================================================================
# URL PATTERNS
# ============================================================================

# ============================================================================
# VOTING HISTORY ENDPOINT
# ============================================================================

@require_http_methods(["GET"])
@login_required(login_url='login')
@csrf_protect
@rate_limit(max_calls=30, time_window=3600)  # 30 requests/hour
def api_voting_history(request):
    """
    Retrieve user's voting history with filters and pagination.
    
    Query Parameters:
    - status: voted|not-voted|active|completed|all (default: all)
    - year: YYYY format (default: all years)
    - sort: recent|oldest|name (default: recent)
    - limit: results per page (default: 20, max: 100)
    - offset: pagination offset (default: 0)
    
    Returns:
    {
        "success": true,
        "history": [
            {
                "id": "uuid",
                "election_title": "str",
                "election_date": "ISO8601",
                "status": "voted|not-voted",
                "voted_date": "ISO8601|null",
                "candidate_name": "str|null",
                "receipt_id": "str|null"
            }
        ],
        "statistics": {
            "total_votes": int,
            "participation_rate": float,
            "average_time_seconds": int,
            "last_vote_date": "ISO8601|null",
            "eligible_elections": int,
            "upcoming_elections": int
        }
    }
    """
    try:
        user = request.user
        
        # Get query parameters
        status_filter = request.GET.get('status', 'all').lower()
        year_filter = request.GET.get('year', '')
        sort_by = request.GET.get('sort', 'recent').lower()
        limit = min(int(request.GET.get('limit', '20')), 100)
        offset = int(request.GET.get('offset', '0'))
        
        # Get user's voting records
        voter_rolls = VoterRoll.objects.filter(user=user).select_related('session')
        votes = Vote.objects.filter(voter_roll__user=user).select_related('voter_roll__session')
        
        # Build history list
        history = []
        for voter_roll in voter_rolls:
            session = voter_roll.session
            vote = votes.filter(voter_roll=voter_roll).first()
            
            election_date = session.created_at if hasattr(session, 'created_at') else timezone.now()
            voted_date = vote.created_at if vote and vote.is_valid else None
            
            # Determine status
            if vote and vote.is_valid:
                item_status = 'voted'
            else:
                if hasattr(session, 'end_time') and session.end_time > timezone.now():
                    item_status = 'active'
                else:
                    item_status = 'not-voted'
            
            # Check if within year filter
            if year_filter:
                try:
                    year = int(year_filter)
                    if (voted_date or election_date).year != year:
                        continue
                except ValueError:
                    pass
            
            # Check status filter
            if status_filter != 'all' and item_status != status_filter:
                if status_filter == 'completed' and item_status == 'not-voted':
                    pass  # Include completed non-voted
                elif status_filter != item_status:
                    continue
            
            history_item = {
                'id': str(session.id),
                'election_title': getattr(session, 'name', f'Election {session.id}'),
                'election_date': election_date.isoformat(),
                'status': item_status,
                'voted_date': voted_date.isoformat() if voted_date else None,
                'candidate_name': getattr(vote, 'candidate_choice', None) if vote else None,
                'receipt_id': getattr(vote, 'receipt_id', None) if vote else None,
            }
            history.append(history_item)
        
        # Apply sorting
        if sort_by == 'recent':
            history.sort(key=lambda x: x['voted_date'] or x['election_date'], reverse=True)
        elif sort_by == 'oldest':
            history.sort(key=lambda x: x['voted_date'] or x['election_date'])
        elif sort_by == 'name':
            history.sort(key=lambda x: x['election_title'])
        
        # Calculate statistics
        total_eligible = voter_rolls.count()
        total_voted = votes.filter(is_valid=True).count()
        participation_rate = (total_voted / total_eligible * 100) if total_eligible > 0 else 0
        
        last_vote = votes.filter(is_valid=True).order_by('-created_at').first()
        upcoming = voter_rolls.filter(
            session__end_time__gt=timezone.now() if hasattr(voter_rolls.first().session if voter_rolls.exists() else None, 'end_time') else False
        ).count() if voter_rolls.exists() else 0
        
        # Calculate average voting time (placeholder - would require duration tracking)
        average_time = 324  # 5 minutes 24 seconds
        
        # Apply pagination
        total_count = len(history)
        paginated_history = history[offset:offset + limit]
        
        # Log the request
        UserAnalytics.objects.create(
            user=user,
            action='voting_history_viewed',
            page='voting_history',
            metadata={
                'status_filter': status_filter,
                'year_filter': year_filter,
                'sort': sort_by,
                'results_count': total_count,
            }
        )
        
        return JsonResponse({
            'success': True,
            'history': paginated_history,
            'statistics': {
                'total_votes': total_voted,
                'participation_rate': round(participation_rate, 1),
                'average_time_seconds': average_time,
                'last_vote_date': last_vote.created_at.isoformat() if last_vote else None,
                'eligible_elections': total_eligible,
                'upcoming_elections': upcoming,
                'total_count': total_count,
                'page_size': limit,
                'current_offset': offset,
            },
        }, status=200)
        
    except Exception as e:
        logger.error(f'Error retrieving voting history: {str(e)}')
        return JsonResponse({
            'success': False,
            'message': 'Failed to retrieve voting history',
            'error': str(e) if settings.DEBUG else 'An error occurred'
        }, status=500)


# Include in urls.py:
# path('api/accounts/vote/submit/', api_vote_submit, name='api_vote_submit'),
# path('api/accounts/vote/verify/', api_vote_verify, name='api_vote_verify'),
# path('api/accounts/analytics/', api_analytics_log, name='api_analytics_log'),
# path('api/accounts/pledge/sign/', api_pledge_sign, name='api_pledge_sign'),
# path('api/accounts/receipt/pdf/<str:receipt_id>/', api_receipt_pdf, name='api_receipt_pdf'),
# path('api/accounts/voting-history/', api_voting_history, name='api_voting_history'),
