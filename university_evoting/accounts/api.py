from django.http import JsonResponse, HttpResponseForbidden, HttpResponseBadRequest
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from django.conf import settings
from django.utils import timezone
from .models import WhistleblowerReport, ReportAttachment
import os

# Defaults
MAX_FILE_SIZE = getattr(settings, 'WHISTLEBLOWER_MAX_FILE_SIZE', 10 * 1024 * 1024)  # 10 MB
ALLOWED_CONTENT_TYPES = getattr(settings, 'WHISTLEBLOWER_ALLOWED_CONTENT_TYPES', [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'image/jpeg',
    'image/png',
    'video/mp4',
    'text/plain',
])

ALLOWED_ROLES = getattr(settings, 'WHISTLEBLOWER_ALLOWED_ROLES', ['whistleblower', 'staff', 'admin', 'committee'])


def _serialize_report(report):
    return {
        'id': report.id,
        'title': report.title,
        'description': report.description,
        'category': report.category,
        'severity': report.severity,
        'status': report.status,
        'anonymous': report.anonymous,
        'election_id': report.election_id,
        'election_name': report.election_name,
        'created_at': report.created_at.isoformat(),
        'has_evidence': report.attachments.exists(),
    }


@require_http_methods(['GET', 'POST'])
def whistleblower_reports(request):
    # GET: role-restricted listing (staff/admin) — require login
    if request.method == 'GET':
        if not getattr(request.user, 'is_authenticated', False):
            return HttpResponseForbidden(JsonResponse({'ok': False, 'error': 'auth_required'}).content)
        profile = getattr(request.user, 'profile', None)
        role = getattr(profile, 'role', None)
        if role not in ALLOWED_ROLES:
            return HttpResponseForbidden(JsonResponse({'ok': False, 'error': 'role_not_allowed'}).content)
        qs = WhistleblowerReport.objects.all()
        # whistleblower role sees only their own reports
        if role == 'whistleblower':
            qs = qs.filter(user=request.user)
        page = int(request.GET.get('page', 1))
        per = int(request.GET.get('per', 20))
        paginator = Paginator(qs, per)
        p = paginator.get_page(page)
        data = {
            'ok': True,
            'reports': [_serialize_report(r) for r in p.object_list],
            'page': p.number,
            'pages': paginator.num_pages,
            'total': paginator.count,
        }
        return JsonResponse(data)

    # POST: create a report — allow anonymous submissions
    title = request.POST.get('title') or request.POST.get('reportTitle')
    description = request.POST.get('description') or request.POST.get('reportDescription')
    category = request.POST.get('category') or request.POST.get('reportCategory') or 'other'
    severity = request.POST.get('severity') or 'medium'
    anonymous = request.POST.get('anonymous') in ['true', '1', 'on', 'True', True]
    election_id = request.POST.get('election_id') or request.POST.get('reportElection')
    election_name = request.POST.get('election_name') or ''

    if not title or not description:
        return HttpResponseBadRequest(JsonResponse({'ok': False, 'error': 'missing_fields', 'message': 'title and description required'}).content)

    # if the submitting user is authenticated, attach them; otherwise leave user null for anonymity
    submit_user = request.user if getattr(request.user, 'is_authenticated', False) else None

    report = WhistleblowerReport.objects.create(
        user=submit_user,
        title=title[:255],
        description=description,
        category=category,
        severity=severity,
        anonymous=bool(anonymous),
        election_id=(int(election_id) if election_id and str(election_id).isdigit() else None),
        election_name=election_name[:255],
        created_at=timezone.now(),
    )

    # Attach files: accept explicit `files` list or any uploaded files (be permissive)
    files = request.FILES.getlist('files')
    if not files:
        files = []
        for key in request.FILES.keys():
            files.extend(request.FILES.getlist(key))
    saved = []
    skipped = []
    for f in files[:10]:  # limit to first 10 files
        reason = None
        if f.size > MAX_FILE_SIZE:
            reason = 'too_large'
        elif f.content_type and f.content_type not in ALLOWED_CONTENT_TYPES:
            reason = 'invalid_type'

        if reason:
            skipped.append({'name': getattr(f, 'name', f.name), 'reason': reason})
            continue

        att = ReportAttachment(report=report)
        att.file.save(f.name, f, save=False)
        att.original_name = getattr(f, 'name', f.name)
        att.content_type = getattr(f, 'content_type', '')
        att.size = f.size
        att.save()
        saved.append({'name': att.original_name, 'id': att.id, 'size': att.size})

    return JsonResponse({'ok': True, 'id': report.id, 'message': 'Report submitted', 'attachments_saved': saved, 'attachments_skipped': skipped})
