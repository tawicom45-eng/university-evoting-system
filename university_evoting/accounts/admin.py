from django.contrib import admin
from django.contrib.auth import get_user_model
from .models_user import User
from .models import Profile, WhistleblowerReport, ReportAttachment, AdminInvite
from django.utils import timezone
from .models import SecurityQuestionSubmission, BlockedIP
from .models import SecurityQuestion, GovernmentIDUpload, IDUploadAttempt, SuspensionLog
from .models import Message, MessageRead


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "student_id", "role")
    search_fields = ("user__username", "student_id")


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "institution_id", "role", "is_active", "is_staff")
    search_fields = ("username", "email", "institution_id")


@admin.register(WhistleblowerReport)
class WhistleblowerReportAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "user", "status", "created_at")
    list_filter = ("status", "category", "severity")
    search_fields = ("title", "description", "user__username", "user__email")


@admin.register(ReportAttachment)
class ReportAttachmentAdmin(admin.ModelAdmin):
    list_display = ("id", "original_name", "report", "size", "uploaded_at")
    search_fields = ("original_name",)


@admin.register(AdminInvite)
class AdminInviteAdmin(admin.ModelAdmin):
    list_display = ("email", "token", "role", "used", "created_at", "expires_at")
    search_fields = ("email", "token")
    readonly_fields = ("token", "created_at")
    actions = ["mark_used"]

    def mark_used(self, request, queryset):
        for inv in queryset:
            inv.used = True
            inv.used_at = timezone.now()
            inv.save()
    mark_used.short_description = "Mark selected invites as used"


@admin.register(SecurityQuestionSubmission)
class SecurityQuestionSubmissionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "submitted_at", "reviewed_at")
    list_filter = ("status",)
    search_fields = ("user__username", "user__email")
    actions = ["mark_approved", "mark_rejected"]

    def mark_approved(self, request, queryset):
        for obj in queryset:
            obj.status = obj.STATUS_APPROVED
            obj.reviewer = request.user
            obj.reviewed_at = timezone.now()
            obj.save()
    mark_approved.short_description = "Mark selected submissions as approved"

    def mark_rejected(self, request, queryset):
        for obj in queryset:
            obj.status = obj.STATUS_REJECTED
            obj.reviewer = request.user
            obj.reviewed_at = timezone.now()
            obj.save()
    mark_rejected.short_description = "Mark selected submissions as rejected"


@admin.register(BlockedIP)
class BlockedIPAdmin(admin.ModelAdmin):
    list_display = ("ip_address", "reason", "created_at", "expires_at")
    search_fields = ("ip_address",)


@admin.register(SecurityQuestion)
class SecurityQuestionAdmin(admin.ModelAdmin):
    list_display = ("order", "short_text", "active", "created_at")
    list_editable = ("order", "active")
    list_display_links = ('short_text',)
    search_fields = ("text",)
    actions = ["populate_default_questions"]

    def short_text(self, obj):
        return obj.text[:60]

    short_text.short_description = 'Question'

    def populate_default_questions(self, request, queryset):
        """Admin action to insert default 10 verification questions if none exist."""
        defaults = [
            'What was the name of your first school?',
            "What is your mother's maiden name?",
            'What city were you born in?',
            'What was your childhood nickname?',
            'What is the name of your first pet?',
            'What was the make of your first car?',
            'What is your favorite teacher\'s name?',
            'In what town or city did your parents meet?',
            'What was the name of your elementary school?',
            'What is the name of the street you grew up on?'
        ]
        created = 0
        for i, q in enumerate(defaults):
            if not SecurityQuestion.objects.filter(text=q).exists():
                SecurityQuestion.objects.create(text=q, order=i+1, active=True)
                created += 1
        self.message_user(request, f"Created {created} default questions.")

    populate_default_questions.short_description = 'Populate default 10 security questions'


@admin.register(GovernmentIDUpload)
class GovernmentIDUploadAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "id_number", "uploaded_at", "verified_at", "image_thumbnail")
    list_filter = ("status", "uploaded_at", "verified_at")
    search_fields = ("user__username", "user__email", "id_number")
    readonly_fields = ("uploaded_at", "verified_at", "image_preview")
    actions = ["mark_approved", "mark_rejected"]

    def image_thumbnail(self, obj):
        if obj.image:
            return f"<img src='{obj.image.url}' width='50' height='40' />"
        return "No image"
    image_thumbnail.allow_tags = True
    image_thumbnail.short_description = 'Preview'

    def image_preview(self, obj):
        if obj.image:
            return f"<img src='{obj.image.url}' width='300' />"
        return "No image"
    image_preview.allow_tags = True
    image_preview.short_description = 'Full Preview'

    def mark_approved(self, request, queryset):
        from .models import GovernmentIDUpload
        for obj in queryset:
            obj.status = GovernmentIDUpload.STATUS_APPROVED
            obj.reviewer = request.user
            obj.verified_at = timezone.now()
            obj.save()
            # Mark user as identity verified
            try:
                profile = obj.user.profile
                profile.attributes['identity_verified'] = True
                profile.attributes['id_verification_method'] = 'government_id'
                profile.attributes['id_verified_date'] = timezone.now().isoformat()
                profile.save()
            except Exception as e:
                self.message_user(request, f"Could not update profile for {obj.user}: {str(e)}", level="warning")
        self.message_user(request, f"Approved {queryset.count()} ID uploads.")
    mark_approved.short_description = "Mark selected uploads as approved"

    def mark_rejected(self, request, queryset):
        from .models import GovernmentIDUpload
        for obj in queryset:
            obj.status = GovernmentIDUpload.STATUS_REJECTED
            obj.reviewer = request.user
            obj.verified_at = timezone.now()
            obj.save()
        self.message_user(request, f"Rejected {queryset.count()} ID uploads.")
    mark_rejected.short_description = "Mark selected uploads as rejected"


@admin.register(IDUploadAttempt)
class IDUploadAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "attempt_count", "last_attempt_at", "has_attempts_remaining")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "attempt_count", "last_attempt_at")
    
    def has_attempts_remaining(self, obj):
        return obj.has_attempts_remaining()
    has_attempts_remaining.boolean = True
    has_attempts_remaining.short_description = 'Attempts Remaining'


@admin.register(SuspensionLog)
class SuspensionLogAdmin(admin.ModelAdmin):
    list_display = ("user", "reason", "suspended_at", "suspended_until", "is_active", "is_suspension_expired")
    list_filter = ("reason", "is_active", "suspended_at")
    search_fields = ("user__username", "user__email", "description")
    readonly_fields = ("suspended_at", "unsuspended_at", "user")
    actions = ["unsuspend_selected"]
    
    def is_suspension_expired(self, obj):
        return obj.is_suspension_expired()
    is_suspension_expired.boolean = True
    is_suspension_expired.short_description = 'Suspension Expired'
    
    def unsuspend_selected(self, request, queryset):
        for obj in queryset:
            if obj.is_active:
                obj.unsuspend('Manually unsuspended by admin')
                # Also unsuspend the user profile
                try:
                    profile = obj.user.profile
                    profile.unsuspend()
                except Exception:
                    pass
        self.message_user(request, f"Unsuspended {queryset.count()} users.")
    unsuspend_selected.short_description = "Manually unsuspend selected users"


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("title", "message_type", "sender", "send_to_all", "recipient_count", "read_count", "created_at")
    list_filter = ("message_type", "send_to_all", "created_at")
    search_fields = ("title", "content", "sender__username")
    readonly_fields = ("created_at", "updated_at", "recipient_count", "read_count")
    filter_horizontal = ("recipients",)
    fieldsets = (
        ("Message Details", {
            "fields": ("title", "content", "message_type", "sender")
        }),
        ("Recipients", {
            "fields": ("send_to_all", "recipients"),
            "description": "If 'Send to All' is checked, message is sent to all active users. Otherwise, select specific recipients."
        }),
        ("Statistics", {
            "fields": ("recipient_count", "read_count"),
            "classes": ("collapse",)
        }),
        ("Metadata", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )
    
    def recipient_count(self, obj):
        count = obj.get_recipient_count()
        return f"{count} user{'s' if count != 1 else ''}"
    recipient_count.short_description = "Recipient Count"
    
    def read_count(self, obj):
        count = obj.get_read_count()
        return f"{count} read"
    read_count.short_description = "Read Status"
    
    def save_model(self, request, obj, form, change):
        if not change:  # Creating new message
            obj.sender = request.user
        super().save_model(request, obj, form, change)


@admin.register(MessageRead)
class MessageReadAdmin(admin.ModelAdmin):
    list_display = ("user", "message", "read_at")
    list_filter = ("read_at",)
    search_fields = ("user__username", "message__title")
    readonly_fields = ("read_at",)
    
    def has_add_permission(self, request):
        return False  # Only auto-created when users read messages
    
    def has_delete_permission(self, request, obj=None):
        return False  # Don't allow deletion of read records
