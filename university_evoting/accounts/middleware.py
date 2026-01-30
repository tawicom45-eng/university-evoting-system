import uuid
from django.http import JsonResponse
from .models import RevokedAccessToken
import logging
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from django.urls import reverse
from .geolocation import is_ip_blocked

logger = logging.getLogger(__name__)

class RevokedAccessTokenMiddleware:
    """Middleware to reject requests with revoked JTI access tokens.

    Expects Authorization header in form: "Bearer <jti>.<random>" where <jti> is the UUID JTI.
    If the JTI exists in RevokedAccessToken and is revoked, respond with 401.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        auth = request.META.get("HTTP_AUTHORIZATION", "")
        if auth.startswith("Bearer "):
            token = auth.split(" ", 1)[1]
            parts = token.split(".")
            if parts:
                jti_str = parts[0]
                try:
                    jti = uuid.UUID(jti_str)
                    revoked = RevokedAccessToken.objects.filter(jti=jti, revoked=True).exists()
                    if revoked:
                        logger.warning("Request with revoked access token", extra={"jti": str(jti)})
                        return JsonResponse({"detail": "token revoked"}, status=401)
                except Exception:
                    # malformed JTI - ignore here and let auth fail downstream
                    pass
        return self.get_response(request)


class RolePortalGuardMiddleware:
    """
    Enforce server-side role access by URL namespace (defense in depth for portal separation).
    - /accounts/committee/ -> staff/admin only
    - /accounts/admin/     -> admin only
    - /accounts/voting/    -> students allowed; staff/admin allowed read but not blocked here
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        user = getattr(request, 'user', None)
        role = getattr(getattr(user, 'profile', None), 'role', None)
        is_staffish = bool(getattr(user, 'is_staff', False) or getattr(user, 'is_superuser', False) or role == 'admin')

        def forbid():
            # Redirect anonymous to login; authenticated but wrong role -> 403
            if not (user and user.is_authenticated):
                return redirect(f"{reverse('accounts:login')}?next={request.path}")
            return HttpResponseForbidden("You do not have access to this area.")

        try:
            if path.startswith('/accounts/committee/'):
                if not (is_staffish or role == 'staff'):
                    return forbid()
            if path.startswith('/accounts/admin/'):
                if not is_staffish:
                    return forbid()
        except Exception:
            logger.exception("RolePortalGuard error")
        return self.get_response(request)


class AdminRedirectMiddleware:
    """Redirect authenticated staff (non-superuser) trying to access Django admin to the comprehensive admin dashboard.

    This prevents staff users from seeing the default Django admin index and routes them to the custom
    `/accounts/admin/dashboard/` portal which provides the tailored admin interface.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            path = request.path
            user = getattr(request, 'user', None)
            # Only act for requests to the admin root (exact) or admin index
            if user and user.is_authenticated and user.is_staff and not user.is_superuser:
                # If user navigates to /admin/ or /admin (no trailing slash), redirect them
                if path == '/admin/' or path == '/admin':
                    from django.shortcuts import redirect
                    from django.urls import reverse
                    try:
                        profile_role = getattr(getattr(user, 'profile', None), 'role', None)
                        if profile_role == 'committee':
                            return redirect(reverse('accounts:committee-dashboard'))
                        if profile_role == 'admin':
                            return redirect(reverse('accounts:admin-dashboard'))
                        # default
                        return redirect(reverse('accounts:admin-dashboard'))
                    except Exception:
                        profile_role = getattr(getattr(user, 'profile', None), 'role', None)
                        if profile_role == 'committee':
                            return redirect('/accounts/committee/dashboard/')
                        return redirect('/accounts/admin/dashboard/')
        except Exception:
            # swallow errors to avoid breaking requests
            logger.exception('AdminRedirectMiddleware error')

        return self.get_response(request)


class SessionIdleTimeoutMiddleware:
    """Middleware to enforce server-side session idle timeout.

    Stores last activity timestamp in the session under `last_activity`.
    If idle time exceeds `SESSION_IDLE_TIMEOUT` (seconds) the user is logged out.
    For AJAX/JSON requests returns 401 JSON; for regular requests redirects to `LOGIN_URL`.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            from django.conf import settings
            from django.utils import timezone
            now_ts = int(timezone.now().timestamp())
            timeout = getattr(settings, 'SESSION_IDLE_TIMEOUT', None)
            if timeout and getattr(request, 'user', None) and request.user.is_authenticated:
                last = request.session.get('last_activity')
                if last is not None:
                    try:
                        last = int(last)
                    except Exception:
                        last = None
                if last and (now_ts - last) > int(timeout):
                    # timeout expired: log out user
                    try:
                        from django.contrib.auth import logout
                        logout(request)
                        request.session.flush()
                    except Exception:
                        pass

                    # return JSON for AJAX/expecting JSON
                    accept = request.META.get('HTTP_ACCEPT', '')
                    is_ajax = request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest' or 'application/json' in accept
                    from django.http import JsonResponse
                    if is_ajax:
                        return JsonResponse({'detail': 'session_expired'}, status=401)
                    else:
                        from django.shortcuts import redirect
                        login_url = getattr(settings, 'LOGIN_URL', '/accounts/login/')
                        return redirect(login_url)

                # update last activity
                request.session['last_activity'] = now_ts
        except Exception:
            # don't break requests on middleware errors
            logger.exception('SessionIdleTimeoutMiddleware error')

        return self.get_response(request)


class ContentSecurityPolicyMiddleware:
    """Adds a basic CSP header. Adjust via CSP_DEFAULT_SRC env if needed."""
    def __init__(self, get_response):
        self.get_response = get_response
        import os
        default_src = os.environ.get("CSP_DEFAULT_SRC", "'self'")
        self.policy = os.environ.get(
            "CSP_HEADER",
            f"default-src {default_src}; img-src 'self' data: https:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none';"
        )

    def __call__(self, request):
        response = self.get_response(request)
        try:
            response["Content-Security-Policy"] = self.policy
        except Exception:
            pass
        return response


class GeoBlockingMiddleware:
    """
    Middleware to block non-Kenyan IP addresses.
    
    Configuration:
    - IP_BLOCKING_ENABLED (default: True) - Enable/disable IP blocking
    - IP_BLOCKING_WHITELIST (default: []) - IPs to always allow
    - IP_BLOCKING_EXCLUDED_PATHS (default: []) - Paths to exclude from blocking
    
    When an IP is blocked, redirects to /accounts/ip-blocked/
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        from django.conf import settings
        self.enabled = getattr(settings, 'IP_BLOCKING_ENABLED', True)
        self.whitelist = getattr(settings, 'IP_BLOCKING_WHITELIST', [])
        # Default excluded paths: allow internal health/static and the ip-blocked page itself.
        # Note: intentionally do NOT exclude the login page so blocked IPs cannot access login.
        self.excluded_paths = getattr(settings, 'IP_BLOCKING_EXCLUDED_PATHS', [
            '/accounts/ip-blocked/',
            '/api/health/',
            '/static/',
            '/media/',
            '/api/password/reset/',
        ])

    def __call__(self, request):
        if not self.enabled:
            return self.get_response(request)

        # Check if path is excluded
        path = request.path
        if any(path.startswith(excluded) for excluded in self.excluded_paths):
            return self.get_response(request)

        # Check if IP is whitelisted
        from .geolocation import GeoLocationService
        ip = GeoLocationService.get_client_ip(request)
        if ip in self.whitelist:
            return self.get_response(request)

        # Check if IP is blocked
        if is_ip_blocked(request):
            logger.warning(f"Blocking non-Kenyan IP: {ip}")
            return redirect('accounts:ip-blocked')

        return self.get_response(request)
