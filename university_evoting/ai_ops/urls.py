from django.urls import path
from .views import (
    ChatStartView, ChatMessageView,
    TicketCreateView, TicketListMeView,
    AdminTicketListView, AdminTicketUpdateView,
    AdminAlertListView, AdminAlertResolveView,
    AdminSupportTicketsPage, AdminSecurityAlertsPage,
)

urlpatterns = [
    path('chat/start', ChatStartView.as_view(), name='ai-chat-start'),
    path('chat/<uuid:conversation_id>/message', ChatMessageView.as_view(), name='ai-chat-message'),
    path('chat/<uuid:conversation_id>', ChatMessageView.as_view(), name='ai-chat-thread'),
    path('support/tickets', TicketCreateView.as_view(), name='support-ticket-create'),
    path('support/tickets/me', TicketListMeView.as_view(), name='support-ticket-me'),
    path('admin/support/tickets', AdminTicketListView.as_view(), name='admin-ticket-list'),
    path('admin/support/tickets/<uuid:ticket_id>', AdminTicketUpdateView.as_view(), name='admin-ticket-update'),
    path('admin/security/alerts', AdminAlertListView.as_view(), name='admin-alert-list'),
    path('admin/security/alerts/<uuid:alert_id>/resolve', AdminAlertResolveView.as_view(), name='admin-alert-resolve'),
    # Admin pages
    path('admin/support-tickets', AdminSupportTicketsPage.as_view(), name='admin-support-tickets-page'),
    path('admin/security-alerts', AdminSecurityAlertsPage.as_view(), name='admin-security-alerts-page'),
]
