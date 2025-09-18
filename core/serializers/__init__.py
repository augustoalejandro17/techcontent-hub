"""
Serializers package for TechContent Hub core functionality.

This package contains base serializers and common serializer functionality
that can be reused across different API modules.

Base serializers:
- TimestampedModelSerializer: Adds created_at/updated_at fields
- CompanySerializer: Basic company information
- UserProfileSerializer: User profile data
- CampaignSerializer: Campaign data with permissions
- ContentSerializer: Content data with approval workflow
"""

from .base import (
    TimestampedModelSerializer,
    CompanySerializer,
    UserProfileSerializer,
    CampaignSerializer,
    ContentSerializer,
)

__all__ = [
    'TimestampedModelSerializer',
    'CompanySerializer',
    'UserProfileSerializer', 
    'CampaignSerializer',
    'ContentSerializer',
]
