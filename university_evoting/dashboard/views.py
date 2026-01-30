from django.contrib.auth import get_user_model
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView
from django.http import JsonResponse
from django.http import HttpResponse
from django.db.models.functions import TruncDate
from django.db.models import Count
import datetime
import csv
from django.conf import settings
import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.contrib.auth import get_user_model
from django.utils.decorators import method_decorator



@method_decorator(staff_member_required, name="dispatch")
class DashboardIndexView(TemplateView):
    template_name = "dashboard/index.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        User = get_user_model()
        ctx["user_count"] = User.objects.count()

        # optional imports for other apps; fail gracefully if app not installed
        try:
            from elections.models import Election

            ctx["election_count"] = Election.objects.count()
        except Exception:
            ctx["election_count"] = None

        try:
            from voting.models import Vote

            ctx["vote_count"] = Vote.objects.count()
        except Exception:
            ctx["vote_count"] = None

        try:
            from posters.models import PosterSubmission

            ctx["poster_submissions"] = PosterSubmission.objects.count()
        except Exception:
            ctx["poster_submissions"] = None

        return ctx


@staff_member_required
def metrics_api(request):
    """Return a minimal JSON metrics payload for internal dashboards.

    Only accessible to staff users. The view is defensive: it attempts to
    collect counts from commonly present apps and returns None when unavailable.
    """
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

    return JsonResponse(data)


@staff_member_required
def metrics_timeseries(request):
    """Return JSON time-series counts for the last 30 days for known models.

    The response format is: { dates: [...], users: [...], poster_submissions: [...] }
    Missing series are omitted or set to null.
    """
    today = datetime.date.today()
    days = 30
    start = today - datetime.timedelta(days=days - 1)
    dates = [(start + datetime.timedelta(days=i)).isoformat() for i in range(days)]

    User = get_user_model()
    users_qs = (
        User.objects.filter(date_joined__date__gte=start)
        .annotate(day=TruncDate("date_joined"))
        .values("day")
        .annotate(count=Count("id"))
        .order_by("day")
    )
    users_map = {r["day"].isoformat(): r["count"] for r in users_qs}
    users_series = [users_map.get(d, 0) for d in dates]

    # Poster submissions (defensive about field names). Use configured mapping first.
    poster_series = None
    try:
        from posters.models import PosterSubmission

        model_key = f"{PosterSubmission._meta.app_label}.{PosterSubmission.__name__}"
        candidate_fields = (
            settings.DASHBOARD_TIMESERIES_FIELDS.get(model_key)
            if hasattr(settings, "DASHBOARD_TIMESERIES_FIELDS")
            else None
        )
        # fallback defaults
        if not candidate_fields:
            candidate_fields = ["created", "created_at", "submitted_at", "created_on", "timestamp"]

        for field in candidate_fields:
            try:
                qs = (
                    PosterSubmission.objects.filter(**{f"{field}__date__gte": start})
                    .annotate(day=TruncDate(field))
                    .values("day")
                    .annotate(count=Count("id"))
                    .order_by("day")
                )
                pm = {r["day"].isoformat(): r["count"] for r in qs}
                poster_series = [pm.get(d, 0) for d in dates]
                break
            except Exception:
                poster_series = None
                continue
    except Exception:
        poster_series = None

    payload = {"dates": dates, "users": users_series}
    if poster_series is not None:
        payload["poster_submissions"] = poster_series

    return JsonResponse(payload)


@staff_member_required
def metrics_export_csv(request):
    """Export the time-series CSV for the last 30 days."""
    # reuse the timeseries logic
    resp = metrics_timeseries(request)
    # metrics_timeseries returns a JsonResponse; parse its content
    try:
        data = json.loads(resp.content.decode())
    except Exception:
        data = {}

    output = HttpResponse(content_type="text/csv")
    output["Content-Disposition"] = "attachment; filename=dashboard_timeseries.csv"
    writer = csv.writer(output)
    headers = ["date", "users"]
    if data.get("poster_submissions") is not None:
        headers.append("poster_submissions")
    writer.writerow(headers)

    for i, d in enumerate(data["dates"]):
        row = [d, data["users"][i]]
        if "poster_submissions" in data:
            row.append(data["poster_submissions"][i])
        writer.writerow(row)

    return output


@staff_member_required
def metrics_prometheus(request):
    """Expose Prometheus metrics if `prometheus_client` is installed.

    Fallback: return 501 Not Implemented when the client is missing.
    """
    try:
        from prometheus_client import CollectorRegistry, Gauge, generate_latest, CONTENT_TYPE_LATEST
    except Exception:
        return HttpResponse("prometheus_client not available", status=501)

    registry = CollectorRegistry()
    g_users = Gauge("evoting_users_total", "Total users", registry=registry)

    User = get_user_model()
    g_users.set(User.objects.count())

    # optional metrics
    try:
        from posters.models import PosterSubmission

        g_posts = Gauge("evoting_poster_submissions_total", "Poster submissions", registry=registry)
        g_posts.set(PosterSubmission.objects.count())
    except Exception:
        pass

    payload = generate_latest(registry)
    return HttpResponse(payload, content_type=CONTENT_TYPE_LATEST)


@method_decorator(staff_member_required, name="dispatch")
class UserListView(View):
    """List users for staff to browse dashboards."""

    def get(self, request):
        User = get_user_model()
        users = User.objects.order_by("username").all()
        return render(request, "dashboard/user_list.html", {"users": users})


@method_decorator(login_required, name="dispatch")
class MyDashboardRedirectView(View):
    def get(self, request):
        return redirect("dashboard:user_dashboard", username=request.user.username)


@login_required
def user_dashboard_view(request, username):
    """Render a dashboard for a given user. Owner or staff can view.

    Role detection is best-effort: checks groups named 'candidates' or 'auditors'
    and falls back to 'voter'. Views include defensive data lookups.
    """
    target = get_object_or_404(get_user_model(), username=username)
    if request.user != target and not request.user.is_staff:
        return HttpResponse(status=403)

    # determine role
    role = "voter"
    try:
        if target.groups.filter(name__iexact="candidates").exists():
            role = "candidate"
        elif target.groups.filter(name__iexact="auditors").exists():
            role = "auditor"
    except Exception:
        # groups may not be used; leave role as voter or use staff
        if target.is_staff:
            role = "admin"

    context = {"target": target, "role": role}

    # candidate-specific data
    if role == "candidate":
        try:
            from elections.models import Candidate, Election

            # best-effort: find elections where this user is candidate
            cand_qs = Candidate.objects.filter(user=target)
            elections = [c.election for c in cand_qs.select_related("election")]
            context["elections"] = elections
        except Exception:
            context["elections"] = []

    # auditor-specific data
    if role == "auditor":
        try:
            from audit.models import AuditLog

            context["recent_audit"] = AuditLog.objects.filter(user=target).order_by("-created")[:20]
        except Exception:
            context["recent_audit"] = []

    # voter-specific data
    if role in ("voter", "candidate"):
        try:
            from voting.models import Vote

            context["votes"] = Vote.objects.filter(user=target)[:50]
        except Exception:
            context["votes"] = []

    template_map = {
        # Use the unified, client-driven dashboard template for voters
        "voter": "dashboard/user_dashboard_base.html",
        "candidate": "dashboard/user_candidate.html",
        "auditor": "dashboard/user_auditor.html",
        "admin": "dashboard/user_admin.html",
    }

    tpl = template_map.get(role, "dashboard/user_voter.html")
    return render(request, tpl, context)


