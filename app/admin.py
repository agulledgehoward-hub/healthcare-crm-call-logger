"""
Django Admin Configuration for Healthcare CRM Call Logger

Provides admin interface for managing:
- Contacts and call records
- Outreach campaigns and pipelines
- Conferences and speakers
- Action items and tasks
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Contact, CallRecord, OutreachCampaign, PipelineStage, OutreachContact,
    Conference, ConferenceSession, Speaker, SpeakerAssignment,
    ActionItem, ActionItemDependency, ActionItemCheckpoint, CallLinkage
)


# ============================================================================
# CORE ADMIN CLASSES
# ============================================================================

@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    """Admin for Contact model."""
    list_display = ['get_full_name', 'email', 'organization', 'is_active', 'created_at']
    list_filter = ['is_active', 'preferred_contact_method', 'created_at']
    search_fields = ['first_name', 'last_name', 'email', 'phone', 'patient_id']
    ordering = ['-created_at']

    fieldsets = (
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'dob', 'preferred_contact_method', 'language_preference')
        }),
        ('Contact Details', {
            'fields': ('email', 'phone', 'phone_extension', 'do_not_call')
        }),
        ('Organization', {
            'fields': ('organization', 'title')
        }),
        ('Patient Information', {
            'fields': ('patient_id', 'mrn'),
            'classes': ('collapse',)
        }),
        ('Address', {
            'fields': ('address', 'city', 'state', 'zip_code'),
            'classes': ('collapse',)
        }),
        ('Status & Notes', {
            'fields': ('is_active', 'notes')
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    get_full_name.short_description = 'Name'


@admin.register(CallRecord)
class CallRecordAdmin(admin.ModelAdmin):
    """Admin for CallRecord model."""
    list_display = ['contact', 'call_type', 'call_outcome', 'duration_seconds', 'call_timestamp', 'call_handler']
    list_filter = ['call_type', 'call_outcome', 'call_timestamp', 'is_follow_up']
    search_fields = ['contact__first_name', 'contact__last_name', 'notes', 'call_handler']
    ordering = ['-call_timestamp']

    fieldsets = (
        ('Call Details', {
            'fields': ('contact', 'call_type', 'call_outcome', 'call_timestamp', 'call_handler')
        }),
        ('Call Parties', {
            'fields': ('caller_id', 'recipient_id'),
            'classes': ('collapse',)
        }),
        ('Duration & Recording', {
            'fields': ('duration_seconds', 'recording_url', 'recording_duration_seconds', 'is_recording_encrypted')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Follow-up', {
            'fields': ('is_follow_up', 'follow_up_date', 'follow_up_action')
        }),
        ('Facility Information', {
            'fields': ('facility_id',)
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']


# ============================================================================
# OUTREACH ADMIN CLASSES
# ============================================================================

@admin.register(OutreachCampaign)
class OutreachCampaignAdmin(admin.ModelAdmin):
    """Admin for OutreachCampaign model."""
    list_display = ['name', 'campaign_type', 'start_date', 'end_date', 'is_active', 'get_contact_count']
    list_filter = ['campaign_type', 'is_active', 'start_date']
    search_fields = ['name', 'description']
    ordering = ['-start_date']

    fieldsets = (
        ('Campaign Information', {
            'fields': ('name', 'description', 'campaign_type', 'is_active')
        }),
        ('Timeline', {
            'fields': ('start_date', 'end_date')
        }),
        ('Goals', {
            'fields': ('target_contacts', 'target_conversions', 'target_calls', 'goal_description')
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']

    def get_contact_count(self, obj):
        return obj.contacts.count()
    get_contact_count.short_description = 'Contacts'


@admin.register(PipelineStage)
class PipelineStageAdmin(admin.ModelAdmin):
    """Admin for PipelineStage model."""
    list_display = ['name', 'stage_order', 'expected_duration_days', 'is_terminal']
    list_filter = ['is_terminal', 'stage_order']
    search_fields = ['name', 'description']
    ordering = ['stage_order']

    fieldsets = (
        ('Stage Information', {
            'fields': ('name', 'description', 'stage_order', 'is_terminal')
        }),
        ('Expected Duration', {
            'fields': ('expected_duration_days',)
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(OutreachContact)
class OutreachContactAdmin(admin.ModelAdmin):
    """Admin for OutreachContact model."""
    list_display = ['contact', 'campaign', 'pipeline_stage', 'priority', 'is_converted', 'last_activity_date']
    list_filter = ['is_converted', 'priority', 'pipeline_stage', 'campaign', 'entered_stage_date']
    search_fields = ['contact__first_name', 'contact__last_name', 'owner', 'campaign__name']
    ordering = ['-last_activity_date']

    fieldsets = (
        ('Contact & Campaign', {
            'fields': ('contact', 'campaign', 'pipeline_stage')
        }),
        ('Timeline', {
            'fields': ('entered_stage_date', 'last_activity_date')
        }),
        ('Activity', {
            'fields': ('call_count', 'priority', 'owner')
        }),
        ('Conversion', {
            'fields': ('is_converted', 'conversion_date', 'exit_reason')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']


# ============================================================================
# CONFERENCE ADMIN CLASSES
# ============================================================================

@admin.register(Conference)
class ConferenceAdmin(admin.ModelAdmin):
    """Admin for Conference model."""
    list_display = ['name', 'event_type', 'start_date', 'location', 'is_active']
    list_filter = ['event_type', 'is_active', 'start_date', 'is_registration_open']
    search_fields = ['name', 'description', 'location']
    ordering = ['-start_date']

    fieldsets = (
        ('Event Information', {
            'fields': ('name', 'description', 'event_type', 'location')
        }),
        ('Timeline', {
            'fields': ('start_date', 'end_date')
        }),
        ('Goals & Registration', {
            'fields': ('expected_attendees', 'recruitment_goal', 'is_active', 'is_registration_open')
        }),
        ('Contact Information', {
            'fields': ('contact_email', 'contact_phone', 'website_url')
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(ConferenceSession)
class ConferenceSessionAdmin(admin.ModelAdmin):
    """Admin for ConferenceSession model."""
    list_display = ['title', 'conference', 'session_type', 'start_time', 'get_attendee_status']
    list_filter = ['session_type', 'conference', 'start_time']
    search_fields = ['title', 'description']
    ordering = ['start_time']

    fieldsets = (
        ('Session Information', {
            'fields': ('conference', 'title', 'description', 'session_type')
        }),
        ('Schedule', {
            'fields': ('start_time', 'end_time', 'location')
        }),
        ('Capacity', {
            'fields': ('max_attendees', 'registered_attendees')
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']

    def get_attendee_status(self, obj):
        return f"{obj.registered_attendees}/{obj.max_attendees}"
    get_attendee_status.short_description = 'Registered/Max'


@admin.register(Speaker)
class SpeakerAdmin(admin.ModelAdmin):
    """Admin for Speaker model."""
    list_display = ['get_full_name', 'is_available', 'previous_speaking_events', 'created_at']
    list_filter = ['is_available', 'expertise_areas']
    search_fields = ['contact__first_name', 'contact__last_name', 'bio']
    ordering = ['contact__last_name']

    fieldsets = (
        ('Speaker Information', {
            'fields': ('contact', 'bio', 'credentials')
        }),
        ('Experience', {
            'fields': ('expertise_areas', 'preferred_session_types', 'previous_speaking_events', 'is_available')
        }),
        ('Media & Links', {
            'fields': ('photo_url', 'linkedin_url', 'website_url')
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']

    def get_full_name(self, obj):
        return f"{obj.contact.first_name} {obj.contact.last_name}"
    get_full_name.short_description = 'Name'


@admin.register(SpeakerAssignment)
class SpeakerAssignmentAdmin(admin.ModelAdmin):
    """Admin for SpeakerAssignment model."""
    list_display = ['get_speaker_name', 'session', 'status', 'invitation_date', 'confirmation_date']
    list_filter = ['status', 'invitation_date', 'confirmation_date']
    search_fields = ['speaker__contact__first_name', 'speaker__contact__last_name', 'session__title']
    ordering = ['invitation_date']

    fieldsets = (
        ('Assignment', {
            'fields': ('speaker', 'session')
        }),
        ('Status', {
            'fields': ('status', 'invitation_date', 'confirmation_date')
        }),
        ('Details', {
            'fields': ('notes', 'travel_required', 'honorarium_amount')
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']

    def get_speaker_name(self, obj):
        return f"{obj.speaker.contact.first_name} {obj.speaker.contact.last_name}"
    get_speaker_name.short_description = 'Speaker'


# ============================================================================
# ACTION ITEM ADMIN CLASSES
# ============================================================================

@admin.register(ActionItem)
class ActionItemAdmin(admin.ModelAdmin):
    """Admin for ActionItem model."""
    list_display = ['title', 'status', 'priority', 'owner', 'due_date', 'get_progress_bar']
    list_filter = ['status', 'priority', 'category', 'due_date']
    search_fields = ['title', 'description', 'owner']
    ordering = ['due_date', '-priority']

    fieldsets = (
        ('Item Information', {
            'fields': ('title', 'description', 'category')
        }),
        ('Status & Progress', {
            'fields': ('status', 'percent_complete', 'blocked_reason')
        }),
        ('Ownership', {
            'fields': ('owner', 'assigned_to')
        }),
        ('Timeline', {
            'fields': ('created_date', 'due_date', 'completed_date')
        }),
        ('Priority & Context', {
            'fields': ('priority', 'conference', 'related_session')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at', 'created_date']

    def get_progress_bar(self, obj):
        percent = obj.percent_complete
        color = 'green' if percent >= 75 else 'orange' if percent >= 50 else 'red'
        return format_html(
            '<div style="width: 100px; height: 10px; background-color: #ddd; border-radius: 5px; overflow: hidden;">'
            '<div style="width: {}px; height: 10px; background-color: {}; border-radius: 5px;"></div></div> {}%',
            percent, color, percent
        )
    get_progress_bar.short_description = 'Progress'


@admin.register(ActionItemCheckpoint)
class ActionItemCheckpointAdmin(admin.ModelAdmin):
    """Admin for ActionItemCheckpoint model."""
    list_display = ['title', 'action_item', 'due_date', 'is_completed', 'completed_date']
    list_filter = ['is_completed', 'due_date']
    search_fields = ['title', 'action_item__title']
    ordering = ['due_date']

    fieldsets = (
        ('Checkpoint Information', {
            'fields': ('action_item', 'title', 'description')
        }),
        ('Timeline', {
            'fields': ('due_date', 'is_completed', 'completed_date')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(ActionItemDependency)
class ActionItemDependencyAdmin(admin.ModelAdmin):
    """Admin for ActionItemDependency model."""
    list_display = ['source_item', 'dependency_type', 'dependent_item']
    list_filter = ['dependency_type']
    search_fields = ['source_item__title', 'dependent_item__title']

    fieldsets = (
        ('Dependency', {
            'fields': ('source_item', 'dependency_type', 'dependent_item')
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']


# ============================================================================
# CALL LINKAGE ADMIN
# ============================================================================

@admin.register(CallLinkage)
class CallLinkageAdmin(admin.ModelAdmin):
    """Admin for CallLinkage model."""
    list_display = ['call', 'context_type', 'get_context_object']
    list_filter = ['context_type', 'created_at']
    search_fields = ['call__id', 'context_notes']

    fieldsets = (
        ('Call Linkage', {
            'fields': ('call', 'context_type')
        }),
        ('Context Links', {
            'fields': ('outreach_contact', 'conference', 'action_item')
        }),
        ('Notes', {
            'fields': ('context_notes',)
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']

    def get_context_object(self, obj):
        if obj.outreach_contact:
            return f"Outreach: {obj.outreach_contact.campaign.name}"
        elif obj.conference:
            return f"Conference: {obj.conference.name}"
        elif obj.action_item:
            return f"Action: {obj.action_item.title}"
        return "—"
    get_context_object.short_description = 'Linked To'
