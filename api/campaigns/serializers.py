"""
Campaign serializers for TechContent Hub.

This module contains serializers for campaign-related API operations.
Currently, campaign serialization is handled through Django admin forms.
Future implementations may include:

- Campaign creation and update serializers
- Campaign listing serializers with filtering
- Campaign state transition serializers
- Creator assignment serializers
- Campaign metrics serializers
"""

from rest_framework import serializers
from core.models import Campaign, CampaignCreator


class CampaignPlaceholderSerializer(serializers.Serializer):
    """
    Placeholder serializer for campaign functionality.
    
    This serves as a template for future campaign serializers.
    Currently, campaign data is managed through Django admin.
    """
    message = serializers.CharField(read_only=True)
    admin_url = serializers.CharField(read_only=True)
    note = serializers.CharField(read_only=True)


# Future serializers to implement:
# - CampaignListSerializer
# - CampaignCreateSerializer  
# - CampaignUpdateSerializer
# - CampaignStateSerializer
# - CampaignCreatorSerializer
