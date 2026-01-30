"""Portal-specific auth views for Option 4 (role-specific entrypoints).

These are intentionally light wrappers around the existing template-based
login/register pages so that each portal URL is hard-bound to a role. They
delegate to shared helper functions to avoid duplicating business logic.
"""

from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.http import HttpRequest, HttpResponse
from django.urls import reverse

from .forms import RegistrationForm
from .models_user import User
from evoting_system.redis_utils import rate_limit, cache_get, cache_set, get_client

LOGIN_LIMIT = 5
LOGIN_TTL = 600  # seconds


def _portal_login(request: HttpRequest, role: str, template: str):
    # lockout check by IP+role
    ip = request.META.get("REMOTE_ADDR", "unknown")
    lock_key = f"lock:{role}:{ip}"
    if cache_get(lock_key):
        return render(request, template, {"error": "Too many attempts. Try again later.", "role": role}, status=429)

    if request.method == "POST":
        username = request.POST.get("username") or request.POST.get("email")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user and user.role == role:
            login(request, user)
            # clear counters on success
            try:
                get_client().delete(f"login:{role}:{ip}")
                get_client().delete(lock_key)
            except Exception:
                pass
            return redirect(_portal_home(role))
        # fallback: invalid or wrong portal
        over = not rate_limit(f"login:{role}:{ip}", LOGIN_LIMIT, LOGIN_TTL)
        if over:
            cache_set(lock_key, "1", LOGIN_TTL)
        ctx = {
            "error": "Invalid credentials for this portal." if not over else "Too many attempts. Try again later.",
            "role": role,
        }
        return render(request, template, ctx, status=401 if not over else 429)
    return render(request, template, {"role": role})


def _portal_register(request: HttpRequest, role: str, template: str):
    ip = request.META.get("REMOTE_ADDR", "unknown")
    if cache_get(f"lock:register:{ip}"):
        return render(request, template, {"error": "Too many attempts. Try again later.", "role": role}, status=429)
    if request.method == "POST":
        if not rate_limit(f"register:{ip}", 5, 900):
            cache_set(f"lock:register:{ip}", "1", 900)
            return render(request, template, {"error": "Too many attempts. Try again later.", "role": role}, status=429)
        form = RegistrationForm(request.POST, allowed_roles=[(role, role.title())])
        if form.is_valid():
            user = form.save()
            # force role and institution_id already set in form.save()
            login(request, user)
            return redirect(_portal_home(role))
    else:
        form = RegistrationForm(allowed_roles=[(role, role.title())])
    return render(request, template, {"form": form, "role": role})


def _portal_home(role: str) -> str:
    if role == "student":
        return reverse("elections_portal:student-dashboard") if _url_exists("elections_portal:student-dashboard") else "/"
    if role == "staff":
        return reverse("elections_portal:staff-dashboard") if _url_exists("elections_portal:staff-dashboard") else "/"
    if role == "admin":
        # Route admin users to the web admin dashboard (not the Django admin site)
        return "/accounts/admin/dashboard/"
    return "/"


def _url_exists(name: str) -> bool:
    from django.urls import resolve, Resolver404

    try:
        resolve(reverse(name))
        return True
    except Exception:
        return False


# Student portal
def portal_login_student(request: HttpRequest):
    return _portal_login(request, role="student", template="accounts/login.html")


def portal_register_student(request: HttpRequest):
    return _portal_register(request, role="student", template="accounts/register.html")


# Staff portal
def portal_login_staff(request: HttpRequest):
    return _portal_login(request, role="staff", template="accounts/login.html")


def portal_register_staff(request: HttpRequest):
    return _portal_register(request, role="staff", template="accounts/register.html")


# Admin portal (login only; registrations are invite-driven elsewhere)
def portal_login_admin(request: HttpRequest):
    return _portal_login(request, role="admin", template="accounts/login.html")
