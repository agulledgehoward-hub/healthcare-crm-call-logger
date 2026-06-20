"""
Healthcare CRM Call Logger Serializers

DRF serializers for:
- Contacts and call records
- Outreach campaigns and pipelines
- Conferences and speakers
- Action items and tasks
"""

from rest_framework import serializers
from .models import (
    Contact, CallRecord, OutreachCampaign, PipelineStage, OutreachContact,
    Conference, ConferenceSession, Speaker, SpeakerAssignment,
    ActionItem, ActionItemDependency, ActionItemCheckpoint, CallLinkage
)


# ============================================================================
# CORE SERIALIZERS
# ============================================================================

class ContactSerializer(serializers.ModelSerializer):
    """Serializer for Contact model."""
    class Meta:
        model = Contact
        fields = [
            'id', 'first_name', 'last_name', 'email', 'phone',
            'phone_extension', 'title', 'organization', 'patient_id',
            'mrn', 'dob', 'address', 'city', 'state', 'zip_code',
            'preferred_contact_method', 'do_not_call', 'language_preference',
            'is_active', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class CallRecordSerializer(serializers.ModelSerializer):
    """Serializer for CallRecord model."""
    contact_display = serializers.StringRelatedField(source='contact', read_only=True)

    class Meta:
        model = CallRecord
        fields = [
            'id', 'contact', 'contact_display', 'call_type', 'call_outcome',
            'caller_id', 'recipient_id', 'duration_seconds', 'call_timestamp',
            'notes', 'recording_url', 'recording_duration_seconds',
            'is_recording_encrypted', 'is_follow_up', 'follow_up_date',
            'follow_up_action', 'call_handler', 'facility_id',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class CallDetailedSerializer(CallRecordSerializer):
    """Extended serializer for CallRecord with full contact details."""
    contact = ContactSerializer(read_only=True)
    linkages = serializers.SerializerMethodField()

    def get_linkages(self, obj):
        """Include call linkage information."""
        linkages = obj.linkages.all()
        return CallLinkageSerializer(linkages, many=True).data


# ============================================================================
# OUTREACH CAMPAIGN SERIALIZERS
# ============================================================================

class OutreachCampaignSerializer(serializers.ModelSerializer):
    """Serializer for OutreachCampaign model."""
    contact_count = serializers.SerializerMethodField()
    converted_count = serializers.SerializerMethodField()

    class Meta:
        model = OutreachCampaign
        fields = [
            'id', 'name', 'description', 'campaign_type', 'start_date',
            'end_date', 'target_contacts', 'target_conversions', 'target_calls',
            'is_active', 'goal_description', 'contact_count', 'converted_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_contact_count(self, obj):
        return obj.contacts.count()

    def get_converted_count(self, obj):
        return obj.contacts.filter(is_converted=True).count()


class PipelineStageSerializer(serializers.ModelSerializer):
    """Serializer for PipelineStage model."""
    contact_count = serializers.SerializerMethodField()

    class Meta:
        model = PipelineStage
        fields = [
            'id', 'name', 'description', 'stage_order',
            'expected_duration_days', 'is_terminal', 'contact_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_contact_count(self, obj):
        return obj.outreachcontact_set.count()


class OutreachContactSerializer(serializers.ModelSerializer):
    """Serializer for OutreachContact model."""
    contact_display = serializers.StringRelatedField(source='contact', read_only=True)
    pipeline_stage_display = serializers.StringRelatedField(source='pipeline_stage', read_only=True)
    campaign_display = serializers.StringRelatedField(source='campaign', read_only=True)

    class Meta:
        model = OutreachContact
        fields = [
            'id', 'contact', 'contact_display', 'campaign', 'campaign_display',
            'pipeline_stage', 'pipeline_stage_display', 'entered_stage_date',
            'last_activity_date', 'call_count', 'is_converted',
            'conversion_date', 'exit_reason', 'priority', 'owner', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class OutreachContactDetailedSerializer(OutreachContactSerializer):
    """Extended serializer with full nested details."""
    contact = ContactSerializer(read_only=True)
    pipeline_stage = PipelineStageSerializer(read_only=True)
    campaign = OutreachCampaignSerializer(read_only=True)


class PipelineDashboardSerializer(serializers.Serializer):
    """Serializer for pipeline analytics dashboard."""
    stage_name = serializers.CharField()
    contact_count = serializers.IntegerField()
    call_count = serializers.IntegerField()
    conversion_rate = serializers.FloatField()
    avg_duration_days = serializers.FloatField()


class CallLinkageSerializer(serializers.ModelSerializer):
    """Serializer for CallLinkage model."""
    class Meta:
        model = CallLinkage
        fields = [
            'id', 'call', 'outreach_contact', 'conference',
            'action_item', 'context_type', 'context_notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


# ============================================================================
# CONFERENCE SERIALIZERS
# ============================================================================

class ConferenceSerializer(serializers.ModelSerializer):
    """Serializer for Conference model."""
    session_count = serializers.SerializerMethodField()
    speaker_count = serializers.SerializerMethodField()

    class Meta:
        model = Conference
        fields = [
            'id', 'name', 'description', 'start_date', 'end_date',
            'location', 'event_type', 'expected_attendees', 'recruitment_goal',
            'is_active', 'is_registration_open', 'contact_email',
            'contact_phone', 'website_url', 'session_count', 'speaker_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_session_count(self, obj):
        return obj.sessions.count()

    def get_speaker_count(self, obj):
        return Speaker.objects.filter(
            assignments__session__conference=obj
        ).distinct().count()


class ConferenceSessionSerializer(serializers.ModelSerializer):
    """Serializer for ConferenceSession model."""
    conference_display = serializers.StringRelatedField(source='conference', read_only=True)
    speakers = serializers.SerializerMethodField()

    class Meta:
        model = ConferenceSession
        fields = [
            'id', 'conference', 'conference_display', 'title', 'description',
            'start_time', 'end_time', 'location', 'session_type',
            'max_attendees', 'registered_attendees', 'speakers',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_speakers(self, obj):
        speakers = obj.speakers.all()
        return SpeakerAssignmentSerializer(speakers, many=True).data


class SpeakerSerializer(serializers.ModelSerializer):
    """Serializer for Speaker model."""
    contact_display = serializers.StringRelatedField(source='contact', read_only=True)
    contact_email = serializers.CharField(source='contact.email', read_only=True)
    contact_phone = serializers.CharField(source='contact.phone', read_only=True)

    class Meta:
        model = Speaker
        fields = [
            'id', 'contact', 'contact_display', 'contact_email', 'contact_phone',
            'bio', 'expertise_areas', 'credentials', 'is_available',
            'preferred_session_types', 'previous_speaking_events',
            'photo_url', 'linkedin_url', 'website_url',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SpeakerAssignmentSerializer(serializers.ModelSerializer):
    """Serializer for SpeakerAssignment model."""
    speaker_display = serializers.StringRelatedField(source='speaker', read_only=True)
    session_display = serializers.StringRelatedField(source='session', read_only=True)
    speaker_name = serializers.CharField(
        source='speaker.contact.get_full_name',
        read_only=True
    )

    class Meta:
        model = SpeakerAssignment
        fields = [
            'id', 'speaker', 'speaker_display', 'speaker_name',
            'session', 'session_display', 'status', 'invitation_date',
            'confirmation_date', 'notes', 'travel_required',
            'honorarium_amount', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SpeakerDetailedSerializer(SpeakerSerializer):
    """Extended serializer with assignments."""
    assignments = SpeakerAssignmentSerializer(many=True, read_only=True)

    class Meta(SpeakerSerializer.Meta):
        fields = SpeakerSerializer.Meta.fields + ['assignments']


# ============================================================================
# ACTION ITEM SERIALIZERS
# ============================================================================

class ActionItemCheckpointSerializer(serializers.ModelSerializer):
    """Serializer for ActionItemCheckpoint model."""
    class Meta:
        model = ActionItemCheckpoint
        fields = [
            'id', 'title', 'description', 'due_date', 'completed_date',
            'is_completed', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ActionItemSerializer(serializers.ModelSerializer):
    """Serializer for ActionItem model."""
    assigned_to_display = serializers.StringRelatedField(source='assigned_to', read_only=True)
    conference_display = serializers.StringRelatedField(source='conference', read_only=True)

    class Meta:
        model = ActionItem
        fields = [
            'id', 'title', 'description', 'status', 'owner', 'assigned_to',
            'assigned_to_display', 'created_date', 'due_date', 'completed_date',
            'priority', 'category', 'conference', 'conference_display',
            'related_session', 'percent_complete', 'notes', 'blocked_reason',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ActionItemDetailedSerializer(ActionItemSerializer):
    """Extended serializer with checkpoints and dependencies."""
    checkpoints = ActionItemCheckpointSerializer(many=True, read_only=True)

    class Meta(ActionItemSerializer.Meta):
        fields = ActionItemSerializer.Meta.fields + ['checkpoints']


class ActionItemDependencySerializer(serializers.ModelSerializer):
    """Serializer for ActionItemDependency model."""
    source_title = serializers.CharField(source='source_item.title', read_only=True)
    dependent_title = serializers.CharField(source='dependent_item.title', read_only=True)

    class Meta:
        model = ActionItemDependency
        fields = [
            'id', 'source_item', 'source_title', 'dependent_item',
            'dependent_title', 'dependency_type', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ActionItemDashboardSerializer(serializers.Serializer):
    """Serializer for action item analytics dashboard."""
    status = serializers.CharField()
    count = serializers.IntegerField()
    due_soon_count = serializers.IntegerField()
    overdue_count = serializers.IntegerField()
    avg_percent_complete = serializers.FloatField()


# ============================================================================
# AGGREGATE SERIALIZERS
# ============================================================================

class CampaignAnalyticsSerializer(serializers.Serializer):
    """Comprehensive campaign analytics serializer."""
    campaign = OutreachCampaignSerializer()
    pipeline_stages = PipelineDashboardSerializer(many=True)
    total_calls = serializers.IntegerField()
    conversion_rate = serializers.FloatField()
    avg_calls_per_contact = serializers.FloatField()


class ConferenceAnalyticsSerializer(serializers.Serializer):
    """Comprehensive conference analytics serializer."""
    conference = ConferenceSerializer()
    sessions = ConferenceSessionSerializer(many=True)
    speakers = SpeakerSerializer(many=True)
    speaker_confirmations = serializers.IntegerField()
    recruitment_calls = serializers.IntegerField()


class ActionItemStatusSerializer(serializers.Serializer):
    """Action item status overview serializer."""
    total_items = serializers.IntegerField()
    completed = serializers.IntegerField()
    in_progress = serializers.IntegerField()
    not_started = serializers.IntegerField()
    blocked = serializers.IntegerField()
    overdue = serializers.IntegerField()
    completion_rate = serializers.FloatField()
