"""
Campaign views for TechContent Hub.

This module contains API views for campaign management.
Currently, campaign operations are handled through Django admin
and core models. Future implementations may include:

- Campaign listing and filtering
- Campaign creation and updates
- Campaign state transitions
- Creator assignment management
- Campaign analytics and reporting
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def campaigns_placeholder(request):
    """
    Placeholder endpoint for campaign functionality.
    
    This endpoint serves as a placeholder for future campaign
    management features. Currently returns a message indicating
    that campaign management is handled through Django admin.
    """
    return Response({
        'message': 'Campaign management is currently handled through Django admin interface.',
        'admin_url': '/admin/core/campaign/',
        'note': 'API endpoints for campaign management will be implemented in future versions.'
    }, status=status.HTTP_200_OK)
