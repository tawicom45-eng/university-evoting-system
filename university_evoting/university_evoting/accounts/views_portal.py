from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.db import transaction
from accounts.forms import RegistrationForm
from evoting_system.redis_utils import rate_limit
from .models_user import User
from elections.models import student_registry, staff_registry if False else None  # placeholder for actual registry models


def _portal_guard(role):
    def decorator(viewfunc):
        def wrapped(request, *args, **kwargs):
            # simple server-side check if user already logged in but wrong portal
            if request.user.is_authenticated:
                prof_role = getattr(getattr(request.user, 'profile', None), 'role', None) or getattr(request.user, 'role', None)
                if prof_role and prof_role != role:
                    return redirect('/')
            return viewfunc(request, *args, **kwargs)
        return wrapped
    return decorator


def _do_login(request, role):
    if request.method == 'POST':
        if not rate_limit(f"login:{request.META.get('REMOTE_ADDR','ip')}", 10, 60):
            messages.error(request, 'Too many attempts. Try again soon.')
            return render(request, 'accounts/login.html', {'portal_role': role})
        username = request.POST.get('username') or request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user and getattr(user, 'role', None) == role:
            login(request, user)
            return redirect('/')
        messages.error(request, 'Invalid credentials or wrong portal.')
    return render(request, 'accounts/login.html', {'portal_role': role})


def portal_login_student(request):
    return _do_login(request, 'student')


def portal_login_staff(request):
    return _do_login(request, 'staff')


def portal_login_admin(request):
    return _do_login(request, 'admin')


def _registry_check(role, institution_id):
    # TODO: replace with real registry model lookups; placeholders to avoid crashes
    return True


@transaction.atomic
def _do_register(request, role):
    if request.method == 'POST':
        if not rate_limit(f"register:{request.META.get('REMOTE_ADDR','ip')}", 5, 300):
            messages.error(request, 'Too many attempts. Try again later.')
            return render(request, 'accounts/register.html', {'portal_role': role})
        form = RegistrationForm(request.POST)
        if form.is_valid():
            inst_id = form.cleaned_data.get('student_id') or form.cleaned_data.get('email')
            if not _registry_check(role, inst_id):
                messages.error(request, 'Institution ID not eligible for this portal.')
                return render(request, 'accounts/register.html', {'portal_role': role, 'form': form})
            user = form.save(commit=False)
            user.role = role
            user.institution_id = inst_id
            user.save()
            form.save_m2m()
            messages.success(request, 'Account created. Please sign in.')
            return redirect(f"/accounts/{role}/login/")
        else:
            messages.error(request, form.errors.as_text())
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'portal_role': role, 'form': form})


def portal_register_student(request):
    return _do_register(request, 'student')


def portal_register_staff(request):
    return _do_register(request, 'staff')
