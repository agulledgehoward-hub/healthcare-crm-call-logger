"""
Healthcare CRM Call Logger Views

REST API viewsets for:
- Contacts and call records
- Outreach campaigns and pipelines
- Conferences and speakers
- Action items and tasks
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Q, F, Avg
from django.utils import timezone
from datetime import timedelta

from .models import (
    Contact, CallRecord, OutreachCampaign, PipelineStage, OutreachContact,
    Conference, ConferenceSession, Speaker, SpeakerAssignment,
    ActionItem, ActionItemDependency, ActionItemCheckpoint, CallLinkage
)
from .serializers import (
    ContactSerializer, CallRecordSerializer, CallDetailedSerializer,
    OutreachCampaignSerializer, PipelineStageSerializer, OutreachContactSerializer,
    OutreachContactDetailedSerializer, PipelineDashboardSerializer,
    ConferenceSerializer, ConferenceSessionSerializer, SpeakerSerializer,
    SpeakerAssignmentSerializer, SpeakerDetailedSerializer,
    ActionItemSerializer, ActionItemDetailedSerializer, ActionItemCheckpointSerializer,
    ActionItemDependencySerializer, CallLinkageSerializer
)


# ============================================================================
# CORE VIEWSETS
# ============================================================================

class ContactViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Contact management.

    Features:
    - Full CRUD operations
    - Filtering by organization, is_active
    - Search by name, email, phone
    """
    queryset = Contact.objects.filter(is_deleted=False)
    serializer_class = ContactSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['organization', 'is_active', 'preferred_contact_method']
    search_fields = ['first_name', 'last_name', 'email', 'phone', 'patient_id']
    ordering_fields = ['last_name', 'created_at', 'updated_at']
    ordering = ['-created_at']

    @action(detail=False, methods=['get'])
    def active_only(self, request):
        """Get only active contacts."""
        queryset = self.queryset.filter(is_active=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def call_history(self, request, pk=None):
        """Get call history for a contact."""
        contact = self.get_object()
        calls = contact.calls.all().order_by('-call_timestamp')[:20]
        serializer = CallRecordSerializer(calls, many=True)
        return Response(serializer.data)


class CallRecordViewSet(viewsets.ModelViewSet):
    """
    ViewSet for CallRecord management.

    Features:
    - Full CRUD operations
    - Filtering by call_type, call_outcome, date range
    - Search capabilities
    - Linkage to campaigns/conferences/action items
    """
    queryset = CallRecord.objects.filter(is_deleted=False).select_related('contact')
    serializer_class = CallDetailedSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['contact', 'call_type', 'call_outcome', 'is_follow_up']
    search_fields = ['contact__first_name', 'contact__last_name', 'notes']
    ordering_fields = ['call_timestamp', 'created_at']
    ordering = ['-call_timestamp']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CallDetailedSerializer
        return CallRecordSerializer

    @action(detail=True, methods=['post'])
    def link_to_campaign(self, request, pk=None):
        """Link a call to an outreach campaign."""
        call = self.get_object()
        outreach_contact_id = request.data.get('outreach_contact_id')

        try:
            outreach_contact = OutreachContact.objects.get(id=outreach_contact_id)
            linkage, created = CallLinkage.objects.get_or_create(
                call=call,
                context_type='outreach',
                defaults={'outreach_contact': outreach_contact}
            )
            serializer = CallLinkageSerializer(linkage)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except OutreachContact.DoesNotExist:
            return Response(
                {'error': 'Outreach contact not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'])
    def link_to_conference(self, request, pk=None):
        """Link a call to a conference."""
        call = self.get_object()
        conference_id = request.data.get('conference_id')

        try:
            conference = Conference.objects.get(id=conference_id)
            linkage, created = CallLinkage.objects.get_or_create(
                call=call,
                context_type='conference',
                defaults={'conference': conference}
            )
            serializer = CallLinkageSerializer(linkage)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Conference.DoesNotExist:
            return Response(
                {'error': 'Conference not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'])
    def link_to_action_item(self, request, pk=None):
        """Link a call to an action item."""
        call = self.get_object()
        action_item_id = request.data.get('action_item_id')

        try:
            action_item = ActionItem.objects.get(id=action_item_id)
            linkage, created = CallLinkage.objects.get_or_create(
                call=call,
                context_type='action_item',
                defaults={'action_item': action_item}
            )
            serializer = CallLinkageSerializer(linkage)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except ActionItem.DoesNotExist:
            return Response(
                {'error': 'Action item not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['get'])
    def recent_calls(self, request):
        """Get recent calls (last 24 hours)."""
        yesterday = timezone.now() - timedelta(days=1)
        queryset = self.queryset.filter(call_timestamp__gte=yesterday)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


# ============================================================================
# OUTREACH VIEWSETS
# ============================================================================

class OutreachCampaignViewSet(viewsets.ModelViewSet):
    """
    ViewSet for OutreachCampaign management.

    Features:
    - Campaign CRUD
    - Filtering by campaign_type, is_active
    - Analytics and performance metrics
    """
    queryset = OutreachCampaign.objects.filter(is_deleted=False)
    serializer_class = OutreachCampaignSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['campaign_type', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['start_date', 'created_at']
    ordering = ['-start_date']

    @action(detail=True, methods=['get'])
    def analytics(self, request, pk=None):
        """Get campaign analytics and performance metrics."""
        campaign = self.get_object()
        total_contacts = campaign.contacts.count()
        converted_contacts = campaign.contacts.filter(is_converted=True).count()
        total_calls = CallRecord.objects.filter(
            linkages__outreach_contact__campaign=campaign
        ).count()

        conversion_rate = (converted_contacts / total_contacts * 100) if total_contacts > 0 else 0
        avg_calls = (total_calls / total_contacts) if total_contacts > 0 else 0

        return Response({
            'campaign': OutreachCampaignSerializer(campaign).data,
            'total_contacts': total_contacts,
            'converted_contacts': converted_contacts,
            'conversion_rate': conversion_rate,
            'total_calls': total_calls,
            'avg_calls_per_contact': avg_calls,
        })

    @action(detail=True, methods=['get'])
    def pipeline_distribution(self, request, pk=None):
        """Get distribution of contacts across pipeline stages."""
        campaign = self.get_object()
        stages = PipelineStage.objects.all()
        data = []

        for stage in stages:
            contacts = campaign.contacts.filter(pipeline_stage=stage)
            stage_calls = CallRecord.objects.filter(
                linkages__outreach_contact__pipeline_stage=stage,
                linkages__outreach_contact__campaign=campaign
            ).count()

            data.append({
                'stage_name': stage.name,
                'contact_count': contacts.count(),
                'call_count': stage_calls,
                'conversion_rate': (contacts.filter(is_converted=True).count() /
                                   contacts.count() * 100) if contacts.exists() else 0,
            })

        return Response(data)


class PipelineStageViewSet(viewsets.ModelViewSet):
    """ViewSet for PipelineStage management."""
    queryset = PipelineStage.objects.filter(is_deleted=False)
    serializer_class = PipelineStageSerializer
    permission_classes = [IsAuthenticated]
    ordering_fields = ['stage_order']
    ordering = ['stage_order']


class OutreachContactViewSet(viewsets.ModelViewSet):
    """
    ViewSet for OutreachContact management.

    Features:
    - Contact in pipeline CRUD
    - Filtering by campaign, pipeline_stage, is_converted
    - Stage transition tracking
    """
    queryset = OutreachContact.objects.filter(is_deleted=False)
    serializer_class = OutreachContactDetailedSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['campaign', 'pipeline_stage', 'is_converted', 'priority']
    search_fields = ['contact__first_name', 'contact__last_name', 'owner']
    ordering_fields = ['last_activity_date', 'entered_stage_date']
    ordering = ['-last_activity_date']

    @action(detail=True, methods=['post'])
    def advance_stage(self, request, pk=None):
        """Advance contact to next pipeline stage."""
        outreach_contact = self.get_object()
        next_stage_id = request.data.get('next_stage_id')

        try:
            next_stage = PipelineStage.objects.get(id=next_stage_id)
            outreach_contact.pipeline_stage = next_stage
            outreach_contact.entered_stage_date = timezone.now().date()
            outreach_contact.last_activity_date = timezone.now().date()
            outreach_contact.save()

            serializer = self.get_serializer(outreach_contact)
            return Response(serializer.data)
        except PipelineStage.DoesNotExist:
            return Response(
                {'error': 'Pipeline stage not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'])
    def convert(self, request, pk=None):
        """Mark contact as converted."""
        outreach_contact = self.get_object()
        outreach_contact.is_converted = True
        outreach_contact.conversion_date = timezone.now().date()
        outreach_contact.save()

        serializer = self.get_serializer(outreach_contact)
        return Response(serializer.data)


# ============================================================================
# CONFERENCE VIEWSETS
# ============================================================================

class ConferenceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Conference management.

    Features:
    - Conference CRUD
    - Filtering by event_type, is_active
    - Analytics on sessions and speakers
    """
    queryset = Conference.objects.filter(is_deleted=False)
    serializer_class = ConferenceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['event_type', 'is_active', 'is_registration_open']
    search_fields = ['name', 'description', 'location']
    ordering_fields = ['start_date', 'created_at']
    ordering = ['-start_date']

    @action(detail=True, methods=['get'])
    def speaker_status(self, request, pk=None):
        """Get speaker recruitment status."""
        conference = self.get_object()
        sessions = conference.sessions.all()

        confirmed = SpeakerAssignment.objects.filter(
            session__conference=conference,
            status='confirmed'
        ).count()
        invited = SpeakerAssignment.objects.filter(
            session__conference=conference,
            status='invited'
        ).count()
        declined = SpeakerAssignment.objects.filter(
            session__conference=conference,
            status='declined'
        ).count()

        return Response({
            'total_sessions': sessions.count(),
            'speakers_confirmed': confirmed,
            'speakers_invited': invited,
            'speakers_declined': declined,
            'confirmation_rate': (confirmed / (confirmed + invited + declined) * 100)
                                if (confirmed + invited + declined) > 0 else 0,
        })


class ConferenceSessionViewSet(viewsets.ModelViewSet):
    """ViewSet for ConferenceSession management."""
    queryset = ConferenceSession.objects.filter(is_deleted=False)
    serializer_class = ConferenceSessionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['conference', 'session_type']
    ordering_fields = ['start_time', 'created_at']
    ordering = ['start_time']


class SpeakerViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Speaker management.

    Features:
    - Speaker profile CRUD
    - Assignment tracking
    - Availability management
    """
    queryset = Speaker.objects.filter(is_deleted=False)
    serializer_class = SpeakerDetailedSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_available']
    search_fields = ['contact__first_name', 'contact__last_name', 'expertise_areas']
    ordering_fields = ['contact__last_name', 'created_at']
    ordering = ['contact__last_name']

    @action(detail=True, methods=['post'])
    def toggle_availability(self, request, pk=None):
        """Toggle speaker availability."""
        speaker = self.get_object()
        speaker.is_available = not speaker.is_available
        speaker.save()

        serializer = self.get_serializer(speaker)
        return Response(serializer.data)


class SpeakerAssignmentViewSet(viewsets.ModelViewSet):
    """ViewSet for SpeakerAssignment management."""
    queryset = SpeakerAssignment.objects.filter(is_deleted=False)
    serializer_class = SpeakerAssignmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['speaker', 'session', 'status']
    ordering_fields = ['invitation_date', 'confirmation_date']
    ordering = ['invitation_date']

    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Confirm speaker assignment."""
        assignment = self.get_object()
        assignment.status = 'confirmed'
        assignment.confirmation_date = timezone.now().date()
        assignment.save()

        serializer = self.get_serializer(assignment)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def decline(self, request, pk=None):
        """Decline speaker assignment."""
        assignment = self.get_object()
        assignment.status = 'declined'
        assignment.save()

        serializer = self.get_serializer(assignment)
        return Response(serializer.data)


# ============================================================================
# ACTION ITEM VIEWSETS
# ============================================================================

class ActionItemViewSet(viewsets.ModelViewSet):
    """
    ViewSet for ActionItem management.

    Features:
    - Action item CRUD
    - Filtering by status, priority, category
    - Progress tracking
    - Deadline management
    """
    queryset = ActionItem.objects.filter(is_deleted=False)
    serializer_class = ActionItemDetailedSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'category', 'conference']
    search_fields = ['title', 'description', 'owner']
    ordering_fields = ['due_date', 'priority', 'created_date']
    ordering = ['due_date', '-priority']

    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get overdue action items."""
        today = timezone.now().date()
        queryset = self.queryset.filter(
            due_date__lt=today,
            status__in=['not_started', 'in_progress', 'blocked']
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Get action item dashboard statistics."""
        today = timezone.now().date()

        stats = {
            'total_items': self.queryset.count(),
            'completed': self.queryset.filter(status='completed').count(),
            'in_progress': self.queryset.filter(status='in_progress').count(),
            'not_started': self.queryset.filter(status='not_started').count(),
            'blocked': self.queryset.filter(status='blocked').count(),
            'overdue': self.queryset.filter(due_date__lt=today, status__in=['not_started', 'in_progress']).count(),
        }

        total = stats['total_items']
        stats['completion_rate'] = (stats['completed'] / total * 100) if total > 0 else 0

        return Response(stats)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Update action item status."""
        action_item = self.get_object()
        new_status = request.data.get('status')

        if new_status in dict(ActionItem._meta.get_field('status').choices):
            action_item.status = new_status
            if new_status == 'completed':
                action_item.completed_date = timezone.now().date()
                action_item.percent_complete = 100
            action_item.save()

            serializer = self.get_serializer(action_item)
            return Response(serializer.data)
        else:
            return Response(
                {'error': 'Invalid status'},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['post'])
    def update_progress(self, request, pk=None):
        """Update action item progress percentage."""
        action_item = self.get_object()
        percent_complete = request.data.get('percent_complete')

        try:
            percent_complete = int(percent_complete)
            if 0 <= percent_complete <= 100:
                action_item.percent_complete = percent_complete
                action_item.save()

                serializer = self.get_serializer(action_item)
                return Response(serializer.data)
            else:
                return Response(
                    {'error': 'Percent complete must be between 0 and 100'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except (TypeError, ValueError):
            return Response(
                {'error': 'Invalid percent_complete value'},
                status=status.HTTP_400_BAD_REQUEST
            )


class ActionItemCheckpointViewSet(viewsets.ModelViewSet):
    """ViewSet for ActionItemCheckpoint management."""
    queryset = ActionItemCheckpoint.objects.filter(is_deleted=False)
    serializer_class = ActionItemCheckpointSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['action_item', 'is_completed']
    ordering_fields = ['due_date']
    ordering = ['due_date']


class ActionItemDependencyViewSet(viewsets.ModelViewSet):
    """ViewSet for ActionItemDependency management."""
    queryset = ActionItemDependency.objects.filter(is_deleted=False)
    serializer_class = ActionItemDependencySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['source_item', 'dependent_item', 'dependency_type']


class CallLinkageViewSet(viewsets.ModelViewSet):
    """ViewSet for CallLinkage management."""
    queryset = CallLinkage.objects.filter(is_deleted=False)
    serializer_class = CallLinkageSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['call', 'context_type']
