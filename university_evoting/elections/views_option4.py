import uuid
from collections import defaultdict
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, Http404, HttpResponseForbidden
from django.shortcuts import render
from django.views.decorators.http import require_GET

from .option4_models import (
    ElectionV2,
    PositionV2,
    CandidateV2,
    PortalUser,
    Department,
)


def _get_election_or_404(election_id):
    try:
        return ElectionV2.objects.get(id=election_id)
    except ElectionV2.DoesNotExist:
        raise Http404("Election not found")


def _candidate_payload(candidate, user_map, dept_map):
    user = user_map.get(candidate.user_id)
    dept = None
    if user:
        dept = dept_map.get(user.department_id)
    return {
        "id": candidate.id,
        "user_id": candidate.user_id,
        "full_name": user.full_name if user else "Unknown",
        "institution_id": user.institution_id if user else None,
        "department": dept.name if dept else None,
        "manifesto": candidate.manifesto or "",
        "photo_url": candidate.photo_url or f"https://picsum.photos/seed/{candidate.user_id}/320/320",
        "status": candidate.status,
        "qr_slug": str(candidate.qr_slug) if getattr(candidate, "qr_slug", None) else None,
    }


def _build_position_context(election_id):
    positions = list(PositionV2.objects.filter(election_id=election_id).order_by("display_order", "name"))
    position_ids = [p.id for p in positions]

    candidates = list(
        CandidateV2.objects.filter(election_id=election_id, position_id__in=position_ids, status="approved")
    )
    user_ids = [c.user_id for c in candidates]
    users = PortalUser.objects.filter(id__in=user_ids)
    departments = Department.objects.filter(id__in=[u.department_id for u in users if u.department_id])

    user_map = {u.id: u for u in users}
    dept_map = {d.id: d for d in departments}

    grouped = defaultdict(list)
    for c in candidates:
        grouped[c.position_id].append(_candidate_payload(c, user_map, dept_map))

    return positions, grouped


@login_required
@require_GET
def positions_api(request, election_id):
    _ = _get_election_or_404(election_id)
    positions = PositionV2.objects.filter(election_id=election_id).order_by("display_order", "name")
    data = [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "display_order": p.display_order,
            "max_winners": p.max_winners,
        }
        for p in positions
    ]
    return JsonResponse({"positions": data})


@login_required
@require_GET
def position_candidates_api(request, election_id, position_id):
    _ = _get_election_or_404(election_id)
    try:
        position = PositionV2.objects.get(id=position_id, election_id=election_id)
    except PositionV2.DoesNotExist:
        raise Http404("Position not found")

    candidates = list(
        CandidateV2.objects.filter(election_id=election_id, position_id=position_id, status="approved")
    )
    user_ids = [c.user_id for c in candidates]
    users = PortalUser.objects.filter(id__in=user_ids)
    depts = Department.objects.filter(id__in=[u.department_id for u in users if u.department_id])
    user_map = {u.id: u for u in users}
    dept_map = {d.id: d for d in depts}

    data = [_candidate_payload(c, user_map, dept_map) for c in candidates]
    return JsonResponse(
        {
            "election_id": str(election_id),
            "position": {"id": position.id, "name": position.name},
            "candidates": data,
        }
    )


@login_required
@require_GET
def election_candidates_api(request, election_id):
    election = _get_election_or_404(election_id)
    positions, grouped = _build_position_context(election_id)
    data = []
    for pos in positions:
        data.append(
            {
                "position": {
                    "id": pos.id,
                    "name": pos.name,
                    "description": pos.description,
                    "display_order": pos.display_order,
                },
                "candidates": grouped.get(pos.id, []),
            }
        )
    return JsonResponse({"election": {"id": election.id, "title": election.title}, "positions": data})


def _require_role(request, allowed):
    role = getattr(getattr(request.user, "profile", None), "role", None)
    if role in allowed or getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False):
        return None
    return HttpResponseForbidden("You do not have access to this ballot.")


@login_required
def student_ballot(request, election_id):
    forbidden = _require_role(request, {"student"})
    if forbidden:
        return forbidden
    election = _get_election_or_404(election_id)
    positions, grouped = _build_position_context(election_id)
    context = {
        "portal_role": "student",
        "election": election,
        "positions": positions,
        "candidates_by_position": grouped,
    }
    return render(request, "elections/ballot.html", context)


@login_required
def staff_ballot(request, election_id):
    forbidden = _require_role(request, {"staff"})
    if forbidden:
        return forbidden
    election = _get_election_or_404(election_id)
    positions, grouped = _build_position_context(election_id)
    context = {
        "portal_role": "staff",
        "election": election,
        "positions": positions,
        "candidates_by_position": grouped,
    }
    return render(request, "elections/ballot.html", context)


@login_required
def admin_candidates_page(request, election_id):
    forbidden = _require_role(request, {"admin"})
    if forbidden:
        return forbidden
    election = _get_election_or_404(election_id)
    positions, grouped = _build_position_context(election_id)
    context = {
        "portal_role": "admin",
        "election": election,
        "positions": positions,
        "candidates_by_position": grouped,
    }
    return render(request, "elections/admin_candidates.html", context)
