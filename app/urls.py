"""
URL Configuration for Healthcare CRM Call Logger API

Provides REST API endpoints for:
- Contacts and calls
- Outreach campaigns and pipelines
- Conferences and speakers
- Action items and tasks
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router and register all viewsets
router = DefaultRouter()

# Core management
router.register(r'contacts', views.ContactViewSet, basename='contact')
router.register(r'calls', views.CallRecordViewSet, basename='call')

# Outreach management
router.register(r'campaigns', views.OutreachCampaignViewSet, basename='campaign')
router.register(r'pipeline-stages', views.PipelineStageViewSet, basename='pipeline-stage')
router.register(r'outreach-contacts', views.OutreachContactViewSet, basename='outreach-contact')

# Conference management
router.register(r'conferences', views.ConferenceViewSet, basename='conference')
router.register(r'sessions', views.ConferenceSessionViewSet, basename='session')
router.register(r'speakers', views.SpeakerViewSet, basename='speaker')
router.register(r'speaker-assignments', views.SpeakerAssignmentViewSet, basename='speaker-assignment')

# Action item management
router.register(r'action-items', views.ActionItemViewSet, basename='action-item')
router.register(r'action-item-checkpoints', views.ActionItemCheckpointViewSet, basename='checkpoint')
router.register(r'action-item-dependencies', views.ActionItemDependencyViewSet, basename='dependency')

# Call linkages
router.register(r'call-linkages', views.CallLinkageViewSet, basename='call-linkage')

# API endpoints
app_name = 'api'

urlpatterns = [
    # Router endpoints
    path('', include(router.urls)),
]
