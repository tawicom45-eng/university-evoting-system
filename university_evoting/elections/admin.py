from django.contrib import admin
from django.urls import path
from django.shortcuts import render, redirect
from django import forms
from django.utils import timezone
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth import get_user_model

from .models import Election, Position, Candidate, ActiveElection, UpcomingElection, CompletedElection


@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "start_time", "end_time", "is_published", "results_posted")
    list_filter = ("is_published", "results_posted", "status", "category")
    actions = ["post_election_results", "mark_as_active", "mark_as_upcoming", "mark_as_completed", "update_status_auto"]
    fieldsets = (
        ("Election Details", {
            "fields": ("name", "description", "category")
        }),
        ("Timing & Status", {
            "fields": ("start_time", "end_time", "status"),
            "description": "Status is automatically computed based on current time. Manual override available below."
        }),
        ("Publication & Results", {
            "fields": ("is_published", "results_posted", "results_posted_at")
        }),
    )
    readonly_fields = ("results_posted_at",)
    search_fields = ("name", "description")
    ordering = ("-start_time",)

    def save_model(self, request, obj, form, change):
        """
        Ensure newly created elections are immediately visible/active to students.
        If times are missing or in the future, start now and run for 3 hours.
        Always publish on save unless the admin explicitly unchecks.
        Auto-update status before saving.
        """
        now = timezone.now()
        if not obj.start_time or obj.start_time > now:
            obj.start_time = now
        if not obj.end_time or obj.end_time <= obj.start_time:
            obj.end_time = obj.start_time + timezone.timedelta(hours=3)
        if obj.is_published is False:
            obj.is_published = True
        
        # Auto-update status based on current time
        obj.update_status()
        
        super().save_model(request, obj, form, change)
        self.message_user(request, f"Election '{obj.name}' saved with status: {obj.get_status_display_formatted()}", level=messages.SUCCESS)
    
    def post_election_results(self, request, queryset):
        """
        Admin action to manually post results for selected elections.
        """
        posted_count = 0
        already_posted = 0
        
        for election in queryset:
            if not election.results_posted:
                try:
                    election.post_results()
                    posted_count += 1
                except Exception as e:
                    self.message_user(
                        request,
                        f"Error posting results for {election.name}: {str(e)}",
                        level=messages.ERROR
                    )
            else:
                already_posted += 1
        
        message = f"Results posted for {posted_count} election(s)."
        if already_posted > 0:
            message += f" {already_posted} election(s) already had results posted."
        
        self.message_user(request, message, level=messages.SUCCESS)
    
    post_election_results.short_description = "Post results for selected elections"
    
    def mark_as_active(self, request, queryset):
        """Mark elections as active"""
        updated = 0
        for election in queryset:
            election.status = 'active'
            election.save()
            updated += 1
        self.message_user(request, f"Marked {updated} election(s) as ACTIVE", level=messages.SUCCESS)
    
    mark_as_active.short_description = "Mark selected elections as ACTIVE"
    
    def mark_as_upcoming(self, request, queryset):
        """Mark elections as upcoming"""
        updated = 0
        for election in queryset:
            election.status = 'upcoming'
            election.save()
            updated += 1
        self.message_user(request, f"Marked {updated} election(s) as UPCOMING", level=messages.SUCCESS)
    
    mark_as_upcoming.short_description = "Mark selected elections as UPCOMING"
    
    def mark_as_completed(self, request, queryset):
        """Mark elections as completed"""
        updated = 0
        for election in queryset:
            election.status = 'completed'
            election.save()
            updated += 1
        self.message_user(request, f"Marked {updated} election(s) as COMPLETED", level=messages.SUCCESS)
    
    mark_as_completed.short_description = "Mark selected elections as COMPLETED"
    
    def update_status_auto(self, request, queryset):
        """Automatically update status based on current time for selected elections"""
        updated = 0
        for election in queryset:
            if election.update_status():
                updated += 1
        self.message_user(request, f"Updated status for {updated} election(s) based on current time", level=messages.SUCCESS)
    
    update_status_auto.short_description = "Auto-update status based on current time"


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ("name", "election")


class IssueSignedLinkForm(forms.Form):
    user = forms.ModelChoiceField(queryset=get_user_model().objects.all(), required=True)
    ttl_minutes = forms.IntegerField(min_value=0, required=False, help_text="Optional TTL in minutes (0 = no expiry)")


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ("name", "position", "approved", "qr_slug")
    list_filter = ("approved",)
    actions = ["issue_signed_link_to_user"]

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:candidate_id>/issue_signed_link/', self.admin_site.admin_view(self.issue_signed_link_view), name='elections_candidate_issue_signed_link'),
        ]
        return custom_urls + urls

    def issue_signed_link_view(self, request, candidate_id):
        # Permission enforced by admin_view wrapper
        candidate = Candidate.objects.filter(id=candidate_id).first()
        if not candidate:
            self.message_user(request, "Candidate not found", level=messages.ERROR)
            return redirect('..')

        if request.method == 'POST':
            form = IssueSignedLinkForm(request.POST)
            if form.is_valid():
                user = form.cleaned_data['user']
                ttl_minutes = form.cleaned_data.get('ttl_minutes')
                from voting.utils_qr import generate_signed_qr_token, token_hash
                from voting.models import QRLink
                token = generate_signed_qr_token(user.id, candidate.id)
                th = token_hash(token)
                expires_at = None
                if ttl_minutes and ttl_minutes > 0:
                    expires_at = timezone.now() + timezone.timedelta(minutes=ttl_minutes)
                QRLink.objects.create(token=token, token_hash=th, user=user, candidate=candidate, expires_at=expires_at)
                self.message_user(request, f"Issued signed link for {user.username} (candidate {candidate.name})", level=messages.SUCCESS)

                # Prepare a preview for the admin: absolute landing URL with token and a QR image
                signed_link = request.build_absolute_uri(reverse('voting-qr-landing', kwargs={'qr_slug': candidate.qr_slug})) + f"?token={token}"
                from urllib.parse import quote_plus
                qr_src = f"https://chart.googleapis.com/chart?chs=200x200&cht=qr&chl={quote_plus(signed_link)}"
                context = dict(
                    self.admin_site.each_context(request),
                    signed_link=signed_link,
                    qr_src=qr_src,
                    candidate=candidate,
                    user=user,
                )
                return render(request, 'admin/elections/issue_signed_link_result.html', context)
        else:
            form = IssueSignedLinkForm()

        context = dict(
            self.admin_site.each_context(request),
            form=form,
            candidate=candidate,
        )
        return render(request, 'admin/elections/issue_signed_link.html', context)

    def issue_signed_link_to_user(self, request, queryset):
        # Keep old action for backward compatibility but recommend using the interactive form
        self.message_user(request, ("Use the 'Issue signed link' admin button on the candidate change page for an interactive experience."), level=messages.WARNING)
    issue_signed_link_to_user.short_description = ("Issue signed link to user (interactive)")


# Register proxy models for convenient admin views filtered by status.
# They reuse the main ElectionAdmin but will be constrained by their
# proxy managers to only show the relevant subset.
admin.site.register(ActiveElection, ElectionAdmin)
admin.site.register(UpcomingElection, ElectionAdmin)
admin.site.register(CompletedElection, ElectionAdmin)
