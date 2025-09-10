"""
Views for content metrics API.

This module provides the CORE endpoints required for the technical test:
- POST/PUT for uploading/updating content metrics
- GET for retrieving content metrics
- Plus endpoints for aggregated metrics (optional)
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from core.models import Content, Campaign, UserProfile
from integrations.elasticsearch.models import ContentMetrics, configure_elasticsearch
from .serializers import ContentMetricsSerializer, ContentMetricsResponseSerializer


def check_metrics_permissions(user, content=None, creator_id=None):
    """
    Check if user has permission to upload/update metrics.
    Only admin and content creator can upload metrics.
    """
    try:
        profile = user.profile
        
        # Admin can upload any metrics
        if profile.user_type == 'administrator':
            return True
            
        # Creator can only upload metrics for their own content
        if profile.user_type == 'creator':
            if content and content.creator == user:
                return True
            if creator_id and str(user.id) == str(creator_id):
                return True
                
        return False
    except UserProfile.DoesNotExist:
        return False


@extend_schema(
    summary="Content metrics operations",
    description="Upload, update, or retrieve metrics for specific content. POST/PUT: Only admin and content creator can upload/update metrics. GET: All authenticated users can retrieve metrics.",
    request=ContentMetricsSerializer,
    responses={
        200: ContentMetricsResponseSerializer,
        400: "Bad request",
        403: "Permission denied",
        404: "Content not found"
    }
)
@api_view(['POST', 'PUT', 'GET'])
@permission_classes([IsAuthenticated])
def content_metrics_view(request, content_id):
    """
    CORE ENDPOINT: Handle content metrics operations.
    POST/PUT /api/metrics/content/{content_id}/ - Upload/Update metrics
    GET /api/metrics/content/{content_id}/ - Retrieve metrics
    """
    if request.method == 'GET':
        return get_content_metrics_data(request, content_id)
    else:
        return upload_or_update_content_metrics(request, content_id)


def get_content_metrics_data(request, content_id):
    """Get metrics for specific content."""
    try:
        # Get the content object to verify it exists
        content = get_object_or_404(Content, id=content_id)
        
        # Configure Elasticsearch
        configure_elasticsearch()
        
        # Get metrics from Elasticsearch
        metrics = ContentMetrics.get_content_metrics(str(content_id))
        
        if not metrics:
            return Response(
                {"error": "Metrics not found for this content"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        return Response(metrics, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {"error": f"Failed to retrieve metrics: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def upload_or_update_content_metrics(request, content_id):
    """Upload or update metrics for content."""
    try:
        # Get the content object
        content = get_object_or_404(Content, id=content_id)
        
        # Check permissions for POST/PUT operations
        if not check_metrics_permissions(request.user, content=content):
            return Response(
                {"error": "Permission denied. Only admin and content creator can upload metrics."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Validate request data
        serializer = ContentMetricsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        metrics_data = serializer.validated_data['metrics']
        
        # Prepare content info
        content_info = {
            'title': content.title,
            'type': content.content_type,
            'url': content.url,
        }
        
        # Configure Elasticsearch
        configure_elasticsearch()
        
        # Create or update metrics in Elasticsearch
        doc = ContentMetrics.create_or_update_metrics(
            content_id=str(content.id),
            campaign_id=str(content.campaign.id),
            creator_id=str(content.creator.id),
            company_id=str(content.campaign.company.id),
            site_id=str(content.campaign.company.site.id),
            metrics_data=metrics_data,
            content_info=content_info
        )
        
        # Update content metrics in Django model
        content.views_count = metrics_data.get('views', 0)
        content.likes_count = metrics_data.get('likes', 0)
        content.shares_count = metrics_data.get('shares', 0)
        content.comments_count = metrics_data.get('comments', 0)
        content.save()
        
        # Return response
        response_data = {
            'content_id': str(content.id),
            'campaign_id': str(content.campaign.id),
            'creator_id': str(content.creator.id),
            'company_id': str(content.campaign.company.id),
            'site_id': str(content.campaign.company.site.id),
            'metrics': metrics_data,
            'content_info': content_info,
            'timestamp': doc.timestamp,
            'updated_at': doc.updated_at,
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {"error": f"Failed to upload metrics: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )




# PLUS ENDPOINTS (Optional for additional evaluation)

@extend_schema(
    summary="Get campaign metrics",
    description="Get aggregated metrics for a campaign (PLUS feature).",
    responses={200: "Aggregated campaign metrics"}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_campaign_metrics(request, campaign_id):
    """
    PLUS ENDPOINT: Get aggregated metrics for campaign.
    GET /api/metrics/campaign/{campaign_id}/
    """
    try:
        # Verify campaign exists and user has access
        campaign = get_object_or_404(Campaign, id=campaign_id)
        
        # Check if user has access to this campaign
        user_profile = request.user.profile
        if user_profile.user_type == 'brand':
            # Brand users can only see their own company's campaigns
            if campaign.company not in request.user.companies.all():
                return Response(
                    {"error": "Permission denied"},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        # Configure Elasticsearch
        configure_elasticsearch()
        
        # Get aggregated metrics
        metrics = ContentMetrics.get_campaign_metrics(str(campaign_id))
        
        # Add campaign info
        metrics.update({
            'campaign_name': campaign.name,
            'company_name': campaign.company.name,
        })
        
        return Response(metrics, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {"error": f"Failed to retrieve campaign metrics: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(
    summary="Get creator metrics",
    description="Get aggregated metrics for a creator (PLUS feature).",
    responses={200: "Aggregated creator metrics"}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_creator_metrics(request, creator_id):
    """
    PLUS ENDPOINT: Get aggregated metrics for creator.
    GET /api/metrics/creator/{creator_id}/
    """
    try:
        # Verify creator exists
        creator = get_object_or_404(User, id=creator_id)
        
        # Check permissions - users can see their own metrics, admins can see all
        user_profile = request.user.profile
        if user_profile.user_type != 'administrator' and request.user.id != int(creator_id):
            return Response(
                {"error": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Configure Elasticsearch
        configure_elasticsearch()
        
        # Get aggregated metrics
        metrics = ContentMetrics.get_creator_metrics(str(creator_id))
        
        # Add creator info
        metrics.update({
            'creator_name': creator.get_full_name() or creator.username,
            'creator_username': creator.username,
        })
        
        return Response(metrics, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {"error": f"Failed to retrieve creator metrics: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )