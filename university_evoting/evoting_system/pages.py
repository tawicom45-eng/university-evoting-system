from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
import json
from django.core.cache import cache
from datetime import timedelta
# from accounts.models import AccountLock  # Model does not exist
from django.conf import settings
from django.core.mail import mail_admins
from django.template.loader import render_to_string
from django.core.mail import EmailMessage, EmailMultiAlternatives
import random
from django.utils import timezone
import logging
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie

try:
    from accounts.models_password_reset import PasswordResetCode
except Exception:
    # fallback if models are organized differently
    try:
        from accounts.models import PasswordResetCode
    except Exception:
        PasswordResetCode = None

from elections.models import Election, Candidate, Position
from posters.models import ApprovedPoster, PosterSubmission
from reports.models import Report, ResultPublication


def elections_list(request):
    qs = Election.objects.filter(is_published=True).order_by('-start_time')[:20]
    elections = []
    for e in qs:
        elections.append({
            'pk': e.pk,
            'title': e.name,
            'description': e.description,
            'starts_at': e.start_time,
            'ends_at': e.end_time,
            'get_absolute_url': f'/elections/{e.pk}/'
        })
    return render(request, 'elections/list.html', {'elections': elections})


def election_detail(request, pk):
    e = get_object_or_404(Election, pk=pk)
    now = timezone.now()
    can_vote = e.start_time <= now <= e.end_time
    ctx = {
        'election': {
            'pk': e.pk,
            'title': e.name,
            'description': e.description,
            'starts_at': e.start_time,
            'ends_at': e.end_time,
            'registered_count': 0,
            'votes_cast': 0,
        },
        'can_vote': can_vote,
    }
    return render(request, 'elections/detail.html', ctx)


def candidates_view(request, pk):
    election = get_object_or_404(Election, pk=pk)
    candidates = []
    for pos in election.positions.all():
        for c in pos.candidates.filter(approved=True):
            candidates.append({'name': c.name, 'position': pos.name, 'photo_url': '', 'qr_code_url': c.get_qr_endpoint(), 'get_absolute_url': f'/candidates/{c.pk}/'})
    return render(request, 'elections/candidates.html', {'election': {'title': election.name}, 'candidates': candidates})


def posters_list_public(request):
    qs = ApprovedPoster.objects.filter(visible=True).select_related('submission')[:30]
    posters = []
    for ap in qs:
        p = ap.submission
        posters.append({'title': p.candidate_name, 'submitter': p.created_by.username if p.created_by else p.candidate_name, 'image_url': p.photo.url if p.photo else '', 'pk': p.pk})
    return render(request, 'posters/list_public.html', {'posters': posters})


def posters_submit(request):
    # Simple GET-rendered form; full handling lives in posters app
    return render(request, 'posters/submit.html')


def reports_generate(request):
    return render(request, 'reports/generate.html')


def reports_list(request):
    qs = Report.objects.all().order_by('-generated_at')[:30]
    return render(request, 'reports/list.html', {'reports': qs})


def results_list(request):
    qs = ResultPublication.objects.select_related('election').order_by('-created_at')[:30]
    results = [{'election': {'title': r.election.name}, 'published_at': r.published_at, 'get_absolute_url': f'/results/{r.pk}/'} for r in qs]
    return render(request, 'results/list.html', {'results': results})


def result_detail(request, pk):
    rp = get_object_or_404(ResultPublication, pk=pk)
    # build simple chart data
    labels = []
    values = []
    return render(request, 'results/detail.html', {'result': {'election': {'title': rp.election.name}, 'labels': labels, 'values': values, 'published_at': rp.published_at}})


def voting_ballot(request, election_pk):
    # Render the ballot template; actual submission handled elsewhere
    election = get_object_or_404(Election, pk=election_pk)
    # Build a minimal ballot structure for template
    ballot = {'questions': []}
    return render(request, 'voting/ballot.html', {'election': {'title': election.name, 'pk': election.pk}, 'ballot': ballot})


def landing(request):
    features = [
        { 'title': 'Bank-Grade Security', 'description': 'End-to-end encryption ensures your vote remains private and tamper-proof.' },
        { 'title': 'One Vote Per Student', 'description': 'Advanced verification prevents duplicate voting while maintaining anonymity.' },
        { 'title': 'Real-Time Results', 'description': 'Watch election results unfold with transparent, auditable counting.' },
        { 'title': 'Identity Protection', 'description': 'Vote anonymization ensures no one can trace your ballot back to you.' },
        { 'title': 'Full Auditability', 'description': 'Complete audit trails for election integrity without compromising privacy.' },
        { 'title': 'Instant & Accessible', 'description': 'Vote from any device, anywhere on campus. Results in seconds, not days.' },
    ]
    stats = [
        {'value': '50K+', 'label': 'Votes Cast'},
        {'value': '99.9%', 'label': 'Uptime'},
        {'value': '100%', 'label': 'Verified'},
        {'value': '0', 'label': 'Security Breaches'},
    ]
    return render(request, 'landing.html', {'features': features, 'stats': stats})


@ensure_csrf_cookie  # set csrftoken so AJAX login requests include a valid token
def login_page(request):
    # If already authenticated, send to dashboard
    try:
        if request.user.is_authenticated:
            return redirect('/dashboard/users/me/')
    except Exception:
        pass
    return render(request, 'accounts/login.html')


def register_page(request):
    # Handle simple registration POST from the template
    from accounts.forms import RegistrationForm
    if request.method == 'POST':
        from django.shortcuts import redirect
        from django.contrib import messages
        from django.contrib.auth import login
        from accounts.forms import RegistrationForm

        # Map POST names to form fields
        data = {
            'first_name': request.POST.get('firstName', '').strip(),
            'last_name': request.POST.get('lastName', '').strip(),
            'student_id': request.POST.get('studentId', '').strip(),
            'role': request.POST.get('role', '').strip(),
            'email': request.POST.get('email', '').strip(),
            'department': request.POST.get('department', '').strip(),
            'year_of_study': request.POST.get('year', '').strip(),
            'password1': request.POST.get('password', '') or request.POST.get('password1', ''),
            'password2': request.POST.get('confirmPassword', '') or request.POST.get('password2', ''),
            'terms': request.POST.get('terms') in ('on', 'true', '1'),
        }

        form = RegistrationForm(data)
        if form.is_valid():
            try:
                user = form.save()
                # Do not auto-login; redirect to login page with success message
                messages.success(request, 'Account created successfully. Please sign in to continue.')
                return redirect('/accounts/login/')
            except Exception as exc:
                messages.error(request, f'Unable to create account: {exc}')
        else:
            # show first form error as message
            for k, v in form.errors.items():
                messages.error(request, f"{k}: {', '.join(v if isinstance(v, list) else [v])}")

        return render(request, 'accounts/register.html', {'form': form})

    # GET: present empty form
    try:
        from accounts.models import Profile
        role_choices = list(getattr(Profile, 'ROLE_CHOICES', []))
    except Exception:
        role_choices = []

    # Ensure 'candidate' is always available as a role option on the registration page
    try:
        if not any(rc[0] == 'candidate' for rc in role_choices):
            role_choices.append(('candidate', 'Candidate'))
    except Exception:
        pass

    # Respect explicit allowed roles from settings, or hide 'admin' in production
    try:
        allowed = getattr(settings, 'REGISTRATION_ALLOWED_ROLES', None)
        if allowed:
            # allowed may be a comma-separated string or list
            if isinstance(allowed, str):
                allowed_list = [a.strip() for a in allowed.split(',') if a.strip()]
            else:
                allowed_list = list(allowed)
            role_choices = [rc for rc in role_choices if rc[0] in allowed_list]
        else:
            if not getattr(settings, 'DEBUG', False):
                # remove admin option in non-debug by default
                role_choices = [rc for rc in role_choices if rc[0] != 'admin']
    except Exception:
        pass

    return render(request, 'accounts/register.html', {'form': RegistrationForm(), 'role_choices': role_choices})


@csrf_exempt  # return JSON instead of CSRF HTML; UI still same-origin + rate limited
def register_api(request, forced_role=None):
    """JSON API endpoint for AJAX registration from the modern register page."""
    from accounts.forms import RegistrationForm
    from django.contrib.auth import login

    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Only POST allowed'}, status=405)
    # Simple per-IP rate limiting: configurable via settings
    LIMIT = getattr(settings, 'REGISTRATION_RATE_LIMIT', 10)
    WINDOW = getattr(settings, 'REGISTRATION_RATE_WINDOW', 60 * 60)
    ip = request.META.get('REMOTE_ADDR', 'anonymous')
    cache_key = f'register:{ip}'
    try:
        count = cache.get(cache_key)
    except Exception:
        count = None

    if count is None:
        try:
            cache.add(cache_key, 1, WINDOW)
            count = 1
        except Exception:
            cache.set(cache_key, 1, WINDOW)
            count = 1
    else:
        if count >= LIMIT:
            return JsonResponse({'success': False, 'message': 'Rate limit exceeded. Try later.'}, status=429)
        try:
            cache.incr(cache_key)
            count += 1
        except Exception:
            # fallback to set
            cache.set(cache_key, count + 1, WINDOW)
            count += 1
    # Try to parse JSON body; fall back to POST dict
    try:
        payload = json.loads(request.body.decode('utf-8')) if request.body else {}
    except Exception:
        payload = {}

    # Map frontend ids to form fields
    data = {
        'first_name': (payload.get('firstName') or request.POST.get('firstName') or '').strip(),
        'last_name': (payload.get('lastName') or request.POST.get('lastName') or '').strip(),
        'student_id': (payload.get('studentId') or request.POST.get('studentId') or '').strip(),
        'admin_id': (payload.get('adminId') or request.POST.get('adminId') or payload.get('uniqueId') or request.POST.get('uniqueId') or '').strip(),
        'role': (payload.get('role') or request.POST.get('role') or '').strip(),
        'email': (payload.get('email') or request.POST.get('email') or '').strip(),
        'department': (payload.get('department') or request.POST.get('department') or '').strip(),
        'year_of_study': (payload.get('year') or request.POST.get('year') or '').strip(),
        'password1': (payload.get('password') or payload.get('password1') or request.POST.get('password') or request.POST.get('password1') or ''),
        'password2': (payload.get('confirmPassword') or payload.get('password2') or request.POST.get('confirmPassword') or request.POST.get('password2') or ''),
        'terms': payload.get('terms') if 'terms' in payload else (request.POST.get('terms') in ('on', 'true', '1')),
    }

    # Enforce role via portal entry; ignore client-supplied role beyond this point
    forced = (forced_role or '').lower().strip()
    if forced not in ('student', 'staff', 'admin'):
        forced = 'student'
    data['role'] = forced

    # Disallow self-service admin signup (must be created via invite/superadmin)
    if forced == 'admin':
        return JsonResponse({'success': False, 'message': 'Admin accounts are created by system administrators. Use the admin invite process.'}, status=403)

    # Restrict form role choices to the forced role
    role_choices = [(forced, forced.title())]
    # Build and validate the registration form
    form = RegistrationForm(data, allowed_roles=role_choices)
    if form.is_valid():
        # Validate invite token for admin role if provided
        invite_token = (payload.get('inviteToken') or request.POST.get('inviteToken') or '').strip()
        requested_role = data.get('role')
        if requested_role == 'admin':
            # require a valid unused AdminInvite for this email
            try:
                from accounts.models import AdminInvite
                inv = AdminInvite.objects.filter(token=invite_token, email__iexact=data.get('email'), used=False).first()
                if not inv:
                    return JsonResponse({'success': False, 'message': 'Invalid or missing invite token for admin registration'}, status=403)
            except Exception:
                return JsonResponse({'success': False, 'message': 'Invite validation failed'}, status=500)

        user = form.save()
        # mark invite used
        if requested_role == 'admin' and invite_token:
            try:
                if inv and not inv.used:
                    inv.used = True
                    from django.utils import timezone as _tz
                    inv.used_at = _tz.now()
                    inv.save()
            except Exception:
                pass
        # Do not auto-login via API; instruct client to go to login page
        return JsonResponse({'success': True, 'message': 'Account created successfully. Please sign in.', 'redirect': '/accounts/login/'} )
    else:
        errors = []
        for k, v in form.errors.items():
            if isinstance(v, (list, tuple)):
                errors.append(f"{k}: {', '.join(v)}")
            else:
                errors.append(f"{k}: {v}")
        return JsonResponse({'success': False, 'message': '; '.join(errors), 'errors': errors}, status=400)


# Portal-specific registration endpoints (role determined by entry point)
@csrf_exempt
def register_api_student(request):
    return register_api(request, forced_role='student')

@csrf_exempt
def register_api_staff(request):
    return register_api(request, forced_role='staff')

@csrf_exempt
def register_api_admin(request):
    return register_api(request, forced_role='admin')

# Portal-specific login endpoints
def login_api_student(request):
    return login_api(request, forced_role='student')

def login_api_staff(request):
    return login_api(request, forced_role='staff')

def login_api_admin(request):
    return login_api(request, forced_role='admin')


def login_api(request, forced_role=None):
    """JSON API endpoint for AJAX login from the modern login page."""
    from django.contrib.auth import authenticate, login
    forced_role = (forced_role or '').lower().strip() if forced_role else None

    if request.method != 'POST':
        return JsonResponse({'ok': False, 'errors': ['Only POST allowed']}, status=405)

    # Rate limiting for login attempts per IP (configurable)
    LIMIT = getattr(settings, 'LOGIN_RATE_LIMIT', 20)
    WINDOW = getattr(settings, 'LOGIN_RATE_WINDOW', 60 * 60)
    ip = request.META.get('REMOTE_ADDR', 'anonymous')
    cache_key = f'login:{ip}'
    try:
        count = cache.get(cache_key)
    except Exception:
        count = None

    if count is None:
        try:
            cache.add(cache_key, 1, WINDOW)
            count = 1
        except Exception:
            cache.set(cache_key, 1, WINDOW)
            count = 1
    else:
        if count >= LIMIT:
            return JsonResponse({'ok': False, 'errors': ['Rate limit exceeded. Try later.']}, status=429)
        try:
            cache.incr(cache_key)
            count += 1
        except Exception:
            cache.set(cache_key, count + 1, WINDOW)
            count += 1

    # parse JSON body
    try:
        payload = json.loads(request.body.decode('utf-8')) if request.body else {}
    except Exception:
        payload = {}

    # accept 'identifier' (preferred) or legacy 'email' field from client
    username_field = (payload.get('identifier') or payload.get('email') or request.POST.get('identifier') or request.POST.get('email') or '').strip()
    password = payload.get('password') or request.POST.get('password') or ''

    # Normalize identifier and check per-account lockout before attempting authentication
    identifier = username_field.strip().lower()
    lock_key = f'lock:user:{identifier}'
    if identifier and cache.get(lock_key):
        return JsonResponse({'ok': False, 'errors': ['Account locked due to too many failed attempts. Try later.']}, status=423)

    # Allow login by ID or email (portal-specific validation below)
    username = username_field.strip()

    # Portal-specific identifier validation before hitting auth
    import re
    if forced_role:
        def is_email(val):
            # Basic email pattern for portal logins
            return re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', val or '') is not None
        def is_id(val):
            return re.fullmatch(r'[A-Za-z0-9/_\\-]{3,64}', val or '') is not None
        if forced_role == 'student':
            # Accept student IDs with optional slashes/hyphens (e.g., U123/456-78)
            if not (is_email(username) or is_id(username)):
                return JsonResponse({'ok': False, 'errors': ['This portal is for students. Use your student ID, institution ID, or email.']}, status=403)
        elif forced_role == 'staff':
            # Staff IDs may include hyphens; keep pattern simple
            if not (is_email(username) or is_id(username)):
                return JsonResponse({'ok': False, 'errors': ['This portal is for staff. Use your staff/payroll number, institution ID, or email.']}, status=403)
        elif forced_role == 'admin':
            if not (is_email(username) or is_id(username)):
                return JsonResponse({'ok': False, 'errors': ['This portal is for admins. Use your admin username, institution ID, or email.']}, status=403)
    user = authenticate(request, username=username, password=password)

    if user is None:
        # try lookup by email or IDs, then authenticate with username
        from django.contrib.auth import get_user_model
        User = get_user_model()
        u = None
        try:
            u = User.objects.filter(email__iexact=username).first()
            if not u:
                u = User.objects.filter(institution_id__iexact=username).first()
            if not u:
                u = User.objects.filter(profile__student_id__iexact=username).first()
        except Exception:
            u = None
        if u:
            user = authenticate(request, username=u.username, password=password)

    if user is not None:
        # Enforce portal role if specified
        portal_role = (forced_role or '').lower().strip()
        profile = getattr(user, 'profile', None)
        actual_role = getattr(profile, 'role', None) or ('admin' if (getattr(user, 'is_staff', False) or getattr(user, 'is_superuser', False)) else None)

        if portal_role == 'student' and actual_role != 'student' and not (getattr(user, 'is_staff', False) or getattr(user, 'is_superuser', False)):
            return JsonResponse({'ok': False, 'errors': ['This portal is for students only.']}, status=403)
        if portal_role == 'staff' and actual_role not in ('staff',) and not getattr(user, 'is_staff', False):
            return JsonResponse({'ok': False, 'errors': ['This portal is for staff only.']}, status=403)
        if portal_role == 'admin' and not (getattr(user, 'is_staff', False) or getattr(user, 'is_superuser', False) or actual_role == 'admin'):
            return JsonResponse({'ok': False, 'errors': ['This portal is for admins only.']}, status=403)

        try:
            # Successful login: clear fail counters and any active locks for identifier
            try:
                if identifier:
                    cache.delete(f'fail:user:{identifier}')
                    cache.delete(f'lock:user:{identifier}')
                    # mark any AccountLock entries inactive
                    AccountLock.objects.filter(identifier=identifier, active=True).update(active=False)
            except Exception:
                pass

            login(request, user)
            # Redirect per portal
            # Default redirect: admins/staff to admin dashboard; others to profile dashboard
            redirect_url = '/accounts/admin/dashboard/' if (getattr(user, 'is_superuser', False) or getattr(user, 'is_staff', False)) else '/dashboard/users/me/'
            try:
                # Prefer attached profile if present
                profile = getattr(user, 'profile', None)
                if not profile:
                    # attempt DB lookup in case OneToOne wasn't cached/created
                    try:
                        from accounts.models import Profile
                        profile = Profile.objects.filter(user=user).first()
                    except Exception:
                        profile = None

                if profile and getattr(profile, 'role', None) == 'student' and not (getattr(user, 'is_staff', False) or getattr(user, 'is_superuser', False)):
                    try:
                        from django.urls import reverse
                        redirect_url = reverse('accounts:voting-home')
                    except Exception:
                        redirect_url = '/accounts/voting/'
                else:
                    # Staff/admin portals -> committee/admin dashboards; otherwise keep default
                    if portal_role == 'staff':
                        redirect_url = '/accounts/committee/dashboard/'
                    elif portal_role == 'admin':
                        redirect_url = '/accounts/admin/dashboard/'
                    else:
                        try:
                            if not (getattr(user, 'is_staff', False) or getattr(user, 'is_superuser', False)) and profile is None:
                                redirect_url = '/accounts/voting/'
                        except Exception:
                            pass
            except Exception:
                # keep default
                pass
            return JsonResponse({'ok': True, 'redirect': redirect_url})
        except Exception as exc:
            return JsonResponse({'ok': False, 'errors': [str(exc)]}, status=500)
    else:
        # increment per-account failed attempt counter and apply lockout if needed
        try:
            if identifier:
                fail_key = f'fail:user:{identifier}'
                threshold = getattr(settings, 'ACCOUNT_LOCKOUT_THRESHOLD', 5)
                base_duration = getattr(settings, 'ACCOUNT_LOCKOUT_DURATION', 15 * 60)
                max_duration = getattr(settings, 'ACCOUNT_LOCKOUT_MAX_DURATION', 24 * 60 * 60)
                current = cache.get(fail_key) or 0
                current += 1
                # store the fail counter with expiration equal to max_duration so exponential increases persist
                cache.set(fail_key, current, max_duration)

                if current >= threshold:
                    # compute exponential backoff: attempts beyond threshold
                    attempts_since_threshold = current - threshold + 1
                    lock_seconds = min(max_duration, base_duration * (2 ** (attempts_since_threshold - 1)))
                    cache.set(lock_key, 1, lock_seconds)

                    # record/update AccountLock entry
                    try:
                        expires_at = timezone.now() + timedelta(seconds=lock_seconds)
                        al, created = AccountLock.objects.get_or_create(identifier=identifier, defaults={'attempts': current, 'expires_at': expires_at, 'active': True, 'reason': 'failed_login'})
                        if not created:
                            al.attempts = current
                            al.expires_at = expires_at
                            al.active = True
                            al.save(update_fields=['attempts','expires_at','active'])

                        # Notify admins about a new lock (best-effort, silent on failure)
                        try:
                            subject = f"Account lock for {identifier}"
                            message = (
                                f"Account identifier: {identifier}\n"
                                f"Attempts: {current}\n"
                                f"Locked until: {expires_at.isoformat()}\n"
                                f"Lock duration (s): {lock_seconds}\n"
                                f"IP: {ip}\n"
                            )
                            mail_admins(subject, message, fail_silently=True)
                        except Exception:
                            pass
                    except Exception:
                        # non-fatal if DB not available
                        pass
        except Exception:
            pass
        return JsonResponse({'ok': False, 'errors': ['Invalid credentials']}, status=400)


def terms(request):
    return render(request, 'terms.html')


def privacy(request):
    return render(request, 'privacy.html')


def forget_password(request):
    return render(request, 'accounts/forget-password.html')


@login_required
def dashboard_view(request):
    """Render the user dashboard and provide basic counts for the frontend."""
    user = request.user
    # prepare simple context values; obtain counts best-effort
    ctx = {
        'user_name': (getattr(user, 'first_name', '') or getattr(user, 'username', 'User')),
        'user_role': 'Verified Voter',
        'notification_count': 0,
        'total_votes': 0,
        'active_elections_count': 0,
    }
    try:
        # notifications: best-effort if notifications app present
        from notifications.models import Notification
        ctx['notification_count'] = Notification.objects.filter(user=user, read=False).count()
    except Exception:
        pass

    try:
        from voting.models import Vote
        ctx['total_votes'] = Vote.objects.filter(created_by=user).count()
    except Exception:
        try:
            # fallback if different field name
            from voting.models import Vote
            ctx['total_votes'] = Vote.objects.filter(user=user).count()
        except Exception:
            pass

    try:
        from elections.models import Election
        ctx['active_elections_count'] = Election.objects.filter(is_published=True, start_time__lte=timezone.now(), end_time__gte=timezone.now()).count()
    except Exception:
        pass

    return render(request, 'dashboard/user_dashboard_base.html', ctx)


@csrf_exempt
def send_password_code(request):
    """API endpoint to send a one-time reset code to the user's email based on identifier."""
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'errors': ['Only POST allowed']}, status=405)

    try:
        payload = json.loads(request.body.decode('utf-8')) if request.body else {}
    except Exception:
        payload = {}

    identifier = (payload.get('identifier') or request.POST.get('identifier') or '').strip()
    if not identifier:
        return JsonResponse({'ok': False, 'errors': ['Identifier required']}, status=400)

    # Rate-limit per identifier to avoid abuse
    try:
        min_interval = int(getattr(settings, 'PASSWORD_RESET_MIN_INTERVAL', 60))
    except Exception:
        min_interval = 60
    id_key = f'pwdcode:last:{identifier.lower()}'
    now_ts = int(timezone.now().timestamp())
    try:
        last_sent = cache.get(id_key)
    except Exception:
        last_sent = None
    if last_sent:
        # compute remaining seconds
        try:
            elapsed = now_ts - int(last_sent)
            remaining = max(0, min_interval - elapsed)
        except Exception:
            remaining = min_interval
        # Clients should respect Retry-After header
        resp = JsonResponse({'ok': False, 'errors': ['Rate limit: try again later.']}, status=429)
        resp['Retry-After'] = str(int(remaining))
        return resp

    # Try to resolve an email for the identifier
    email = None
    from django.contrib.auth import get_user_model
    User = get_user_model()
    try:
        # If looks like email, try direct lookup
        if '@' in identifier:
            u = User.objects.filter(email__iexact=identifier).first()
            if u:
                email = u.email
        else:
            # try lookup by Profile.student_id
            from accounts.models import Profile
            p = Profile.objects.filter(student_id__iexact=identifier).select_related('user').first()
            if not p:
                # Fallback: normalize by stripping non-alphanumeric chars and compare
                try:
                    import re
                    norm_id = re.sub(r'[^A-Za-z0-9]', '', identifier).lower()
                    # iterate profiles with non-null student_id and compare normalized values
                    for cand in Profile.objects.filter(student_id__isnull=False).select_related('user')[:1000]:
                        try:
                            if re.sub(r'[^A-Za-z0-9]', '', (cand.student_id or '')).lower() == norm_id:
                                p = cand
                                break
                        except Exception:
                            continue
                except Exception:
                    p = None
            if p and p.user and p.user.email:
                email = p.user.email
    except Exception:
        email = None

    if not email:
        # If not found, support a dev-only debug option to return codes for private testing
        allow_debug_unknown = getattr(settings, 'DEV_ALLOW_DEBUG_CODES', False) and getattr(settings, 'DEBUG', False)
        if not allow_debug_unknown:
            # Record the request for rate-limiting and return generic OK
            try:
                cache.set(id_key, now_ts, timeout=min_interval)
            except Exception:
                pass
            # We don't reveal whether the identifier exists; but for UX we can return ok
            return JsonResponse({'ok': True, 'message': 'If an account exists, a reset code was sent to the associated email.'})

    # generate 6-digit code (always generated so local DEBUG testers can see it)
    code = '{:06d}'.format(random.randint(0, 999999))
    duration = getattr(settings, 'PASSWORD_RESET_CODE_TTL', 120)  # seconds
    expires_at = timezone.now() + timedelta(seconds=duration)

    # save code if we resolved an email, or if we're in dev debug mode for unknown identifiers
    prc = None
    try:
        save_code = bool(email) or (not email and allow_debug_unknown)
    except Exception:
        save_code = bool(email)
    if save_code:
        try:
            prc = PasswordResetCode.objects.create(code=code, identifier=identifier.lower(), expires_at=expires_at)
        except Exception:
            # best effort: proceed without DB
            prc = None

    # Render email HTML
    try:
        context = {
            'code': code,
            'recipient': email,
            'request_ip': request.META.get('REMOTE_ADDR', ''),
            'expires_at': expires_at,
            'duration': duration,
            'request_time': timezone.now(),
        }
        # render both plain-text and HTML alternatives
        text = render_to_string('accounts/email.txt', context)
        html = render_to_string('accounts/email.html', context)
        subject = 'Your University eVoting password reset code'
        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@university.edu')
        try:
            msg = EmailMultiAlternatives(subject, text, from_email, [email])
            msg.attach_alternative(html, 'text/html')
            msg.send(fail_silently=False)
        except Exception:
            logger = logging.getLogger(__name__)
            logger.exception("Error sending password reset email to %s", email)
    except Exception:
        logger = logging.getLogger(__name__)
        logger.exception("Error rendering password reset email for %s", email)

    # Include the code in the response during DEBUG to assist local development/testing.
    response = {'ok': True, 'message': 'If an account exists, a reset code was sent to the associated email.'}
    try:
        if getattr(settings, 'DEBUG', False):
            # safe for local dev only — include generated code to allow testing
            # include for resolved emails, or for unknown identifiers when DEV_ALLOW_DEBUG_CODES is enabled
            if email or allow_debug_unknown:
                response['debug_code'] = code
                response['debug_email'] = email
            else:
                # do not include code when not allowed
                pass
    except Exception:
        pass

    # Write generated code to the configured logger. The `password_codes`
    # logger is configured in settings.LOGGING to use a RotatingFileHandler
    # (logs/password_codes.log) and console output. This allows server-side
    # rotation and centralized control via settings.
    try:
        entry = f"{timezone.now().isoformat()}\t{identifier}\t{code}\temail={email}"
        logger = logging.getLogger('password_codes')
        logger.info(entry)
    except Exception:
        # non-fatal if logging fails
        pass

    # record last-sent timestamp for rate-limiting
    try:
        cache.set(id_key, now_ts, timeout=min_interval)
    except Exception:
        pass

    return JsonResponse(response)


def verify_password_code(request):
    """API endpoint to verify a one-time reset code.
    Expects JSON: { identifier: string, code: string }
    """
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'errors': ['Only POST allowed']}, status=405)

    try:
        payload = json.loads(request.body.decode('utf-8')) if request.body else {}
    except Exception:
        payload = {}

    identifier = (payload.get('identifier') or request.POST.get('identifier') or '').strip()
    code = (payload.get('code') or request.POST.get('code') or '').strip()
    if not identifier or not code:
        return JsonResponse({'ok': False, 'errors': ['Identifier and code required']}, status=400)

    from django.utils import timezone as djtime
    try:
        prc = PasswordResetCode.objects.filter(identifier__iexact=identifier.lower(), code=code, used=False).order_by('-created_at').first()
        if not prc:
            # fallback: compare normalized identifiers (strip non-alphanum) for flexibility
            try:
                import re
                norm = re.sub(r'[^A-Za-z0-9]', '', identifier).lower()
                for cand in PasswordResetCode.objects.filter(code=code, used=False).order_by('-created_at')[:50]:
                    try:
                        if re.sub(r'[^A-Za-z0-9]', '', (cand.identifier or '')).lower() == norm:
                            prc = cand
                            break
                    except Exception:
                        continue
            except Exception:
                prc = None
        if not prc:
            return JsonResponse({'ok': False, 'errors': ['Invalid code']}, status=400)

        if prc.expires_at and prc.expires_at < djtime.now():
            return JsonResponse({'ok': False, 'errors': ['Code expired']}, status=400)

        # mark used (best-effort)
        try:
            prc.used = True
            prc.save(update_fields=['used'])
        except Exception:
            pass

        return JsonResponse({'ok': True})
    except Exception:
        return JsonResponse({'ok': False, 'errors': ['Internal error']}, status=500)


def reset_password(request):
    """API endpoint to reset the user's password using identifier+code.
    Expects JSON: { identifier, code, new_password }
    """
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'errors': ['Only POST allowed']}, status=405)

    try:
        payload = json.loads(request.body.decode('utf-8')) if request.body else {}
    except Exception:
        payload = {}

    identifier = (payload.get('identifier') or request.POST.get('identifier') or '').strip()
    code = (payload.get('code') or request.POST.get('code') or '').strip()
    new_password = (payload.get('new_password') or request.POST.get('new_password') or '').strip()

    if not identifier or not code or not new_password:
        return JsonResponse({'ok': False, 'errors': ['Identifier, code and new password required']}, status=400)

    from django.utils import timezone as djtime
    from django.contrib.auth import get_user_model

    try:
        prc = PasswordResetCode.objects.filter(identifier=identifier.lower(), code=code, used=False).order_by('-created_at').first()
        if not prc:
            return JsonResponse({'ok': False, 'errors': ['Invalid code']}, status=400)

        if prc.expires_at and prc.expires_at < djtime.now():
            return JsonResponse({'ok': False, 'errors': ['Code expired']}, status=400)

        # find user
        User = get_user_model()
        user = None
        if '@' in identifier:
            user = User.objects.filter(email__iexact=identifier).first()
        else:
                from accounts.models import Profile
                p = Profile.objects.filter(student_id__iexact=identifier).select_related('user').first()
                if not p:
                    try:
                        import re
                        norm_id = re.sub(r'[^A-Za-z0-9]', '', identifier).lower()
                        for cand in Profile.objects.filter(student_id__isnull=False).select_related('user')[:1000]:
                            try:
                                if re.sub(r'[^A-Za-z0-9]', '', (cand.student_id or '')).lower() == norm_id:
                                    p = cand
                                    break
                            except Exception:
                                continue
                    except Exception:
                        p = None
                if p and p.user:
                    user = p.user

        if not user:
            # For privacy don't reveal; return generic message
            return JsonResponse({'ok': False, 'errors': ['Unable to reset password']}, status=400)

        # set password
        try:
            user.set_password(new_password)
            user.save(update_fields=['password'])
        except Exception:
            return JsonResponse({'ok': False, 'errors': ['Failed to set password']}, status=500)

        # mark code used
        try:
            prc.used = True
            prc.save(update_fields=['used'])
        except Exception:
            pass

        return JsonResponse({'ok': True})
    except Exception:
        return JsonResponse({'ok': False, 'errors': ['Internal error']}, status=500)
