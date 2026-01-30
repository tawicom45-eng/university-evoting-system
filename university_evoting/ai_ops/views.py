import uuid, json, os, time
from django.utils import timezone
from django.views import View
from django.shortcuts import get_object_or_404, render, redirect
from django.core.cache import cache
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from .models import AIConversation, AIMessage, SupportTicket, SecurityAlert, TICKET_STATUS
from .providers import get_provider
from .permissions import IsAdminRole
from audit.models import AuditLog

from evoting_system.redis_utils import rate_limit as redis_rate_limit

AI_RATE = int(os.environ.get("AI_RATE_LIMIT_PER_MINUTE", "30")) if 'os' in globals() else 30

def portal_for_user(user):
    role = getattr(getattr(user, 'profile', None), 'role', None) or getattr(user, 'role', None) or ''
    if role == 'admin': return 'admin'
    if role == 'staff': return 'staff'
    return 'students'

def rate_limit(key):
    # enforce per-minute limit using Redis atomic counter
    return redis_rate_limit(f"ai_rate:{key}", AI_RATE, 60)

# ---- API Views ----
class ChatStartView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    def post(self, request):
        if not rate_limit(request.user.id):
            return Response({"detail": "Rate limit"}, status=429)
        convo = AIConversation.objects.create(user=request.user, portal=portal_for_user(request.user))
        AuditLog.objects.create(user=request.user, action='ai.chat.start', meta=f"portal={convo.portal}")
        return Response({"conversation_id": convo.id})


class ChatMessageView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    def post(self, request, conversation_id):
        if not rate_limit(request.user.id):
            return Response({"detail": "Rate limit"}, status=429)
        convo = get_object_or_404(AIConversation, id=conversation_id, user=request.user)
        text = request.data.get("message", "").strip()
        if not text:
            return Response({"detail": "message required"}, status=400)
        if any(bad in text.lower() for bad in ('hack', 'bypass', 'exploit', 'tamper', 'ddos')):
            return Response({"reply": "I cannot help with that request."})
        AIMessage.objects.create(conversation=convo, sender='user', message=text)
        ctx = [{"sender": m.sender, "text": m.message} for m in convo.messages.order_by('created_at')]
        reply = get_provider().generate_reply(convo.portal, ctx, text)
        AIMessage.objects.create(conversation=convo, sender='ai', message=reply)
        AuditLog.objects.create(user=request.user, action='ai.chat.message', meta='chat')
        return Response({"reply": reply})

    def get(self, request, conversation_id):
        convo = get_object_or_404(AIConversation, id=conversation_id, user=request.user)
        msgs = [{"sender": m.sender, "message": m.message, "created_at": m.created_at} for m in convo.messages.order_by('created_at')]
        return Response({"messages": msgs})


class TicketCreateView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    def post(self, request):
        if not rate_limit(f"ticket:{request.user.id}"):
            return Response({"detail": "Rate limit"}, status=429)
        subj = request.data.get("subject", "").strip()
        desc = request.data.get("description", "").strip()
        if not subj or not desc:
            return Response({"detail": "subject and description required"}, status=400)
        portal = portal_for_user(request.user)
        triage = get_provider().triage_ticket(subj, desc, portal)
        with transaction.atomic():
            t = SupportTicket.objects.create(
                id=uuid.uuid4(),
                user=request.user,
                portal=portal,
                subject=subj,
                description=desc,
                category=triage.get('category', 'other'),
                priority=triage.get('priority', 'medium'),
                ai_summary=triage.get('summary'),
                ai_suggested_action=triage.get('suggested_action'),
            )
            AuditLog.objects.create(user=request.user, action='ai.ticket.created', meta=t.subject)
        return Response({"ticket_id": t.id})


class TicketListMeView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request):
        tickets = SupportTicket.objects.filter(user=request.user).order_by('-created_at')
        data = [{
            "id": t.id, "subject": t.subject, "status": t.status, "priority": t.priority,
            "category": t.category, "created_at": t.created_at, "ai_summary": t.ai_summary
        } for t in tickets]
        return Response(data)


class AdminTicketListView(APIView):
    permission_classes = (IsAdminRole,)
    def get(self, request):
        qs = SupportTicket.objects.all().order_by('-created_at')
        data = [{
            "id": t.id, "user": getattr(t.user, 'username', None), "portal": t.portal,
            "subject": t.subject, "status": t.status, "priority": t.priority,
            "category": t.category, "created_at": t.created_at
        } for t in qs]
        return Response(data)


class AdminTicketUpdateView(APIView):
    permission_classes = (IsAdminRole,)
    def post(self, request, ticket_id):
        return self._update(request, ticket_id)
    def patch(self, request, ticket_id):
        return self._update(request, ticket_id)
    def _update(self, request, ticket_id):
        t = get_object_or_404(SupportTicket, id=ticket_id)
        status_val = request.data.get("status")
        note = request.data.get("admin_note")
        if status_val and status_val in dict(t._meta.get_field('status').choices):
            t.status = status_val
        if note is not None:
            t.admin_note = note
        if t.status == 'resolved':
            t.resolved_at = timezone.now()
            t.resolved_by = request.user
        t.save()
        AuditLog.objects.create(user=request.user, action='ai.ticket.updated', meta=str(ticket_id))
        return Response({"ok": True})


class AdminAlertListView(APIView):
    permission_classes = (IsAdminRole,)
    def get(self, request):
        alerts = SecurityAlert.objects.order_by('-created_at')
        data = [{
            "id": a.id, "severity": a.severity, "title": a.title, "description": a.description,
            "metadata": a.metadata, "created_at": a.created_at, "resolved_at": a.resolved_at
        } for a in alerts]
        return Response(data)


class AdminAlertResolveView(APIView):
    permission_classes = (IsAdminRole,)
    def post(self, request, alert_id):
        return self._resolve(request, alert_id)
    def patch(self, request, alert_id):
        return self._resolve(request, alert_id)
    def _resolve(self, request, alert_id):
        a = get_object_or_404(SecurityAlert, id=alert_id)
        a.resolved_at = timezone.now()
        a.resolved_by = request.user
        a.resolution_note = request.data.get("note", "")
        a.save()
        AuditLog.objects.create(user=request.user, action='ai.alert.resolved', meta=str(alert_id))
        return Response({"ok": True})


# ---- Page views (admin) ----
class AdminSupportTicketsPage(View):
    def get(self, request):
        if not IsAdminRole().has_permission(request, self):
            return redirect('/accounts/login/?next=' + request.path)
        tickets = SupportTicket.objects.select_related('user').order_by('-created_at')
        return render(request, 'ai_ops/admin_support_tickets.html', {
            'tickets': tickets,
            'status_choices': TICKET_STATUS,
        })

    def post(self, request):
        return self.get(request)


class AdminSecurityAlertsPage(View):
    def get(self, request):
        if not IsAdminRole().has_permission(request, self):
            return redirect('/accounts/login/?next=' + request.path)
        alerts = SecurityAlert.objects.order_by('-created_at')
        return render(request, 'ai_ops/admin_security_alerts.html', {'alerts': alerts})

    def post(self, request):
        return self.get(request)
