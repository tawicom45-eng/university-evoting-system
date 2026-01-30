from django.contrib import admin
from django.contrib.auth import get_user_model
from django.http import HttpResponse, HttpResponseForbidden
from django.template.loader import render_to_string


def admin_dashboard_view(request):
    """Simple admin-only dashboard view showing key metrics."""
    # First check if authenticated
    if not request.user or not request.user.is_authenticated:
        from django.shortcuts import redirect
        return redirect('/accounts/login/?next=/accounts/admin/dashboard/')
    
    # Then check if staff/admin
    if not request.user.is_staff and not request.user.is_superuser:
        return HttpResponseForbidden("Forbidden: Admin access required")

    User = get_user_model()
    data = {"user_count": User.objects.count()}

    try:
        from elections.models import Election

        data["election_count"] = Election.objects.count()
    except Exception:
        data["election_count"] = None

    try:
        from voting.models import Vote

        data["vote_count"] = Vote.objects.count()
    except Exception:
        data["vote_count"] = None

    try:
        from posters.models import PosterSubmission

        data["poster_submissions"] = PosterSubmission.objects.count()
    except Exception:
        data["poster_submissions"] = None

    html = render_to_string("dashboard/admin_dashboard.html", data, request=request)
    return HttpResponse(html)
