"""
Suspension Enforcement Middleware

Prevents suspended users from logging in or accessing the system.
Automatically checks suspension status on every request.
"""

from django.utils import timezone
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib.auth.models import AnonymousUser
import logging

logger = logging.getLogger(__name__)


class SuspensionEnforcementMiddleware:
    """
    Middleware to enforce user suspensions.
    - Redirects suspended users to suspension page
    - Prevents login if user is suspended
    - Logs suspension enforcement actions
    """
    
    # Paths that don't require suspension check
    EXCLUDED_PATHS = [
        '/accounts/login/',
        '/accounts/register/',
        '/accounts/suspended/',
        '/accounts/suspension-expired/',
        '/static/',
        '/media/',
        '/admin/',
        '/api/auth/',
        '/api/',
    ]
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Check suspension status for authenticated users
        if request.user and request.user.is_authenticated:
            self._enforce_suspension(request)
        
        response = self.get_response(request)
        return response

    def _enforce_suspension(self, request):
        """Enforce suspension by redirecting if needed."""
        user = request.user
        
        # Check if path is excluded from suspension checks
        if any(request.path.startswith(path) for path in self.EXCLUDED_PATHS):
            return

        try:
            profile = user.profile
        except Exception:
            return

        # Check if suspension period has expired
        if profile.is_suspended and profile.suspension_until:
            if timezone.now() >= profile.suspension_until:
                # Suspension has expired - unsuspend user
                logger.info(f"Auto-unsuspending user {user.username} - suspension period expired")
                profile.unsuspend()
                return

        # Check if user is currently suspended
        if profile.is_suspension_active():
            logger.warning(
                f"Suspension enforced for user {user.username} "
                f"(until {profile.suspension_until}). Redirecting to suspension page."
            )
            # Redirect to suspension page
            redirect_path = f"{reverse('account-suspended')}?reason={profile.suspension_reason or 'Account suspended'}"
            raise SuspensionException(redirect_path)

    def process_exception(self, request, exception):
        """Handle SuspensionException by redirecting user."""
        if isinstance(exception, SuspensionException):
            return redirect(exception.redirect_path)
        return None


class SuspensionException(Exception):
    """Custom exception for suspension enforcement."""
    def __init__(self, redirect_path):
        self.redirect_path = redirect_path
        super().__init__(f"User suspended. Redirecting to: {redirect_path}")
