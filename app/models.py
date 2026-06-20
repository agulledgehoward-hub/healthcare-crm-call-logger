"""
Healthcare CRM Call Logger Models

Provides data models for:
- Call logging and recording
- Contact and patient management
- Outreach campaign pipeline tracking
- Conference and speaker management
- Action item and task tracking
- HIPAA-compliant audit trails
"""

from django.db import models
from django.core.validators import URLValidator, MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.contrib.postgres.fields import ArrayField
from django_cryptography.fields import EncryptedTextField, EncryptedCharField
from enum import Enum
import uuid


class BaseModel(models.Model):
    """Base model with common fields for audit trails and timestamps."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255, null=True, blank=True)
    updated_by = models.CharField(max_length=255, null=True, blank=True)
    is_deleted = models.BooleanField(default=False)

    class Meta:
        abstract = True


# ============================================================================
# CORE CALL LOGGING MODELS
# ============================================================================

class CallType(models.TextChoices):
    """Call direction types."""
    INBOUND = 'inbound', 'Inbound Call'
    OUTBOUND = 'outbound', 'Outbound Call'
    MISSED = 'missed', 'Missed Call'
    VOICEMAIL = 'voicemail', 'Voicemail'


class CallOutcome(models.TextChoices):
    """Call outcome types."""
    COMPLETED = 'completed', 'Completed'
    SCHEDULED = 'scheduled', 'Appointment Scheduled'
    CALLBACK = 'callback', 'Callback Requested'
    VOICEMAIL_LEFT = 'voicemail_left', 'Voicemail Left'
    DISCONNECTED = 'disconnected', 'Disconnected'
    TRANSFERRED = 'transferred', 'Transferred'
    OTHER = 'other', 'Other'


class Contact(BaseModel):
    """Patient or healthcare organization contact."""
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = EncryptedCharField(max_length=254, null=True, blank=True)
    phone = EncryptedCharField(max_length=20)
    phone_extension = models.CharField(max_length=20, blank=True)
    title = models.CharField(max_length=200, blank=True)
    organization = models.CharField(max_length=255, blank=True)

    # Patient information
    patient_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    mrn = EncryptedCharField(max_length=50, null=True, blank=True)  # Medical Record Number
    dob = models.DateField(null=True, blank=True)

    # Address
    address = EncryptedTextField(null=True, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=2, blank=True)
    zip_code = models.CharField(max_length=10, blank=True)

    # Contact preferences
    preferred_contact_method = models.CharField(
        max_length=20,
        choices=[('phone', 'Phone'), ('email', 'Email'), ('sms', 'SMS')],
        default='phone'
    )
    do_not_call = models.BooleanField(default=False)
    language_preference = models.CharField(max_length=20, default='en')

    # Metadata
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['last_name', 'first_name']
        indexes = [
            models.Index(fields=['patient_id']),
            models.Index(fields=['phone']),
            models.Index(fields=['email']),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class CallRecord(BaseModel):
    """Call logging record with HIPAA compliance."""
    contact = models.ForeignKey(Contact, on_delete=models.PROTECT, related_name='calls')
    call_type = models.CharField(max_length=20, choices=CallType.choices)
    call_outcome = models.CharField(max_length=20, choices=CallOutcome.choices, default='other')

    # Call details
    caller_id = EncryptedCharField(max_length=20, null=True, blank=True)
    recipient_id = EncryptedCharField(max_length=20, null=True, blank=True)
    duration_seconds = models.IntegerField(validators=[MinValueValidator(0)])
    call_timestamp = models.DateTimeField()

    # Call notes and recording
    notes = EncryptedTextField()
    recording_url = models.URLField(null=True, blank=True, validators=[URLValidator()])
    recording_duration_seconds = models.IntegerField(null=True, blank=True)
    is_recording_encrypted = models.BooleanField(default=True)

    # Call classification
    is_follow_up = models.BooleanField(default=False)
    follow_up_date = models.DateField(null=True, blank=True)
    follow_up_action = models.CharField(max_length=255, blank=True)

    # Audit trail for compliance
    call_handler = models.CharField(max_length=255)
    facility_id = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['-call_timestamp']
        indexes = [
            models.Index(fields=['contact', 'call_timestamp']),
            models.Index(fields=['call_type', 'call_timestamp']),
        ]

    def __str__(self):
        return f"{self.call_type} call with {self.contact} on {self.call_timestamp}"


# ============================================================================
# OUTREACH PIPELINE MODELS
# ============================================================================

class OutreachCampaign(BaseModel):
    """Healthcare outreach campaign."""
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()
    campaign_type = models.CharField(
        max_length=50,
        choices=[
            ('recruitment', 'Recruitment'),
            ('retention', 'Retention'),
            ('engagement', 'Engagement'),
            ('follow_up', 'Follow-up'),
            ('other', 'Other'),
        ]
    )

    # Campaign timeline
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    # Goals and metrics
    target_contacts = models.IntegerField(validators=[MinValueValidator(0)])
    target_conversions = models.IntegerField(validators=[MinValueValidator(0)])
    target_calls = models.IntegerField(validators=[MinValueValidator(0)])

    # Status
    is_active = models.BooleanField(default=True)
    goal_description = models.TextField(blank=True)

    class Meta:
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['is_active', 'start_date']),
        ]

    def __str__(self):
        return self.name


class PipelineStage(BaseModel):
    """Outreach pipeline stages."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    stage_order = models.IntegerField(validators=[MinValueValidator(0)])
    expected_duration_days = models.IntegerField(validators=[MinValueValidator(0)], default=7)
    is_terminal = models.BooleanField(default=False)  # Terminal stages (won/lost)

    class Meta:
        ordering = ['stage_order']
        unique_together = ['stage_order']

    def __str__(self):
        return self.name


class OutreachContact(BaseModel):
    """Healthcare organization contact in outreach pipeline."""
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name='outreach_opportunities')
    campaign = models.ForeignKey(OutreachCampaign, on_delete=models.CASCADE, related_name='contacts')
    pipeline_stage = models.ForeignKey(PipelineStage, on_delete=models.PROTECT)

    # Tracking
    entered_stage_date = models.DateField(auto_now_add=True)
    last_activity_date = models.DateField(null=True, blank=True)
    call_count = models.IntegerField(default=0, validators=[MinValueValidator(0)])

    # Outcome
    is_converted = models.BooleanField(default=False)
    conversion_date = models.DateField(null=True, blank=True)
    exit_reason = models.CharField(max_length=255, blank=True)

    # Additional info
    priority = models.CharField(
        max_length=20,
        choices=[('high', 'High'), ('medium', 'Medium'), ('low', 'Low')],
        default='medium'
    )
    owner = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-last_activity_date', 'entered_stage_date']
        unique_together = ['contact', 'campaign']
        indexes = [
            models.Index(fields=['campaign', 'pipeline_stage']),
            models.Index(fields=['is_converted']),
        ]

    def __str__(self):
        return f"{self.contact.first_name} - {self.campaign.name} ({self.pipeline_stage.name})"


class CallLinkage(BaseModel):
    """Associate calls with campaigns, conferences, and action items."""
    call = models.ForeignKey(CallRecord, on_delete=models.CASCADE, related_name='linkages')

    # Link to different contexts (optional, at least one should be set)
    outreach_contact = models.ForeignKey(OutreachContact, on_delete=models.CASCADE, null=True, blank=True)
    conference = models.ForeignKey('Conference', on_delete=models.CASCADE, null=True, blank=True)
    action_item = models.ForeignKey('ActionItem', on_delete=models.CASCADE, null=True, blank=True)

    # Context notes
    context_type = models.CharField(
        max_length=50,
        choices=[
            ('outreach', 'Outreach'),
            ('conference', 'Conference'),
            ('action_item', 'Action Item'),
        ]
    )
    context_notes = models.TextField(blank=True)

    class Meta:
        unique_together = ['call', 'context_type']

    def __str__(self):
        return f"Call {self.call.id} - {self.context_type}"


# ============================================================================
# CONFERENCE & SPEAKER MODELS
# ============================================================================

class Conference(BaseModel):
    """Conference or event."""
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()

    # Event details
    start_date = models.DateField()
    end_date = models.DateField()
    location = models.CharField(max_length=255)

    # Event type
    event_type = models.CharField(
        max_length=50,
        choices=[
            ('conference', 'Conference'),
            ('summit', 'Summit'),
            ('webinar', 'Webinar'),
            ('workshop', 'Workshop'),
            ('other', 'Other'),
        ]
    )

    # Goals
    expected_attendees = models.IntegerField(validators=[MinValueValidator(0)])
    recruitment_goal = models.IntegerField(validators=[MinValueValidator(0)])

    # Status
    is_active = models.BooleanField(default=True)
    is_registration_open = models.BooleanField(default=True)

    # Contact info
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20, blank=True)
    website_url = models.URLField(null=True, blank=True, validators=[URLValidator()])

    class Meta:
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['is_active', 'start_date']),
        ]

    def __str__(self):
        return self.name


class ConferenceSession(BaseModel):
    """Session or track within a conference."""
    conference = models.ForeignKey(Conference, on_delete=models.CASCADE, related_name='sessions')
    title = models.CharField(max_length=255)
    description = models.TextField()

    # Schedule
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    location = models.CharField(max_length=255, blank=True)

    # Session type
    session_type = models.CharField(
        max_length=50,
        choices=[
            ('keynote', 'Keynote'),
            ('panel', 'Panel Discussion'),
            ('workshop', 'Workshop'),
            ('presentation', 'Presentation'),
            ('networking', 'Networking'),
            ('other', 'Other'),
        ],
        default='presentation'
    )

    # Capacity
    max_attendees = models.IntegerField(validators=[MinValueValidator(1)])
    registered_attendees = models.IntegerField(default=0, validators=[MinValueValidator(0)])

    class Meta:
        ordering = ['start_time']
        indexes = [
            models.Index(fields=['conference', 'start_time']),
        ]

    def __str__(self):
        return f"{self.conference.name} - {self.title}"


class Speaker(BaseModel):
    """Conference speaker or presenter."""
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name='speaking_engagements')

    # Speaker info
    bio = models.TextField()
    expertise_areas = ArrayField(models.CharField(max_length=100), default=list)
    credentials = models.CharField(max_length=500, blank=True)

    # Speaking status
    is_available = models.BooleanField(default=True)
    preferred_session_types = ArrayField(models.CharField(max_length=50), default=list)

    # Experience
    previous_speaking_events = models.IntegerField(default=0, validators=[MinValueValidator(0)])

    # Media
    photo_url = models.URLField(null=True, blank=True, validators=[URLValidator()])
    linkedin_url = models.URLField(null=True, blank=True, validators=[URLValidator()])
    website_url = models.URLField(null=True, blank=True, validators=[URLValidator()])

    class Meta:
        unique_together = ['contact']

    def __str__(self):
        return f"Speaker: {self.contact.first_name} {self.contact.last_name}"


class SpeakerAssignment(BaseModel):
    """Assign speaker to conference session."""
    speaker = models.ForeignKey(Speaker, on_delete=models.CASCADE, related_name='assignments')
    session = models.ForeignKey(ConferenceSession, on_delete=models.CASCADE, related_name='speakers')

    # Assignment status
    status = models.CharField(
        max_length=50,
        choices=[
            ('invited', 'Invited'),
            ('interested', 'Interested'),
            ('confirmed', 'Confirmed'),
            ('declined', 'Declined'),
            ('completed', 'Completed'),
        ],
        default='invited'
    )

    # Timeline
    invitation_date = models.DateField()
    confirmation_date = models.DateField(null=True, blank=True)

    # Notes
    notes = models.TextField(blank=True)
    travel_required = models.BooleanField(default=False)
    honorarium_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    class Meta:
        unique_together = ['speaker', 'session']
        ordering = ['invitation_date']

    def __str__(self):
        return f"{self.speaker.contact.first_name} - {self.session.title}"


# ============================================================================
# ACTION ITEM & TASK MODELS
# ============================================================================

class ActionItem(BaseModel):
    """Action item or task."""
    title = models.CharField(max_length=255)
    description = models.TextField()

    # Status
    status = models.CharField(
        max_length=50,
        choices=[
            ('not_started', 'Not Started'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('blocked', 'Blocked'),
            ('cancelled', 'Cancelled'),
        ],
        default='not_started'
    )

    # Ownership
    owner = models.CharField(max_length=255)
    assigned_to = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True)

    # Timeline
    created_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    completed_date = models.DateField(null=True, blank=True)

    # Priority and category
    priority = models.CharField(
        max_length=20,
        choices=[('high', 'High'), ('medium', 'Medium'), ('low', 'Low')],
        default='medium'
    )
    category = models.CharField(
        max_length=100,
        choices=[
            ('conference', 'Conference'),
            ('outreach', 'Outreach'),
            ('follow_up', 'Follow-up'),
            ('deliverable', 'Deliverable'),
            ('other', 'Other'),
        ],
        default='other'
    )

    # Relationships
    conference = models.ForeignKey(Conference, on_delete=models.SET_NULL, null=True, blank=True)
    related_session = models.ForeignKey(ConferenceSession, on_delete=models.SET_NULL, null=True, blank=True)

    # Progress tracking
    percent_complete = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    # Notes
    notes = models.TextField(blank=True)
    blocked_reason = models.TextField(blank=True)

    class Meta:
        ordering = ['due_date', '-priority']
        indexes = [
            models.Index(fields=['status', 'due_date']),
            models.Index(fields=['owner', 'status']),
        ]

    def __str__(self):
        return self.title


class ActionItemDependency(BaseModel):
    """Track dependencies between action items."""
    source_item = models.ForeignKey(ActionItem, on_delete=models.CASCADE, related_name='depends_on')
    dependent_item = models.ForeignKey(ActionItem, on_delete=models.CASCADE, related_name='blocks')

    # Dependency type
    dependency_type = models.CharField(
        max_length=50,
        choices=[
            ('blocks', 'Blocks'),
            ('blocked_by', 'Blocked By'),
            ('related', 'Related To'),
        ],
        default='blocked_by'
    )

    class Meta:
        unique_together = ['source_item', 'dependent_item']

    def __str__(self):
        return f"{self.source_item.title} -> {self.dependent_item.title}"


class ActionItemCheckpoint(BaseModel):
    """Milestone or checkpoint for action items."""
    action_item = models.ForeignKey(ActionItem, on_delete=models.CASCADE, related_name='checkpoints')

    title = models.CharField(max_length=255)
    description = models.TextField()

    due_date = models.DateField()
    completed_date = models.DateField(null=True, blank=True)

    is_completed = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['due_date']

    def __str__(self):
        return f"{self.action_item.title} - {self.title}"
