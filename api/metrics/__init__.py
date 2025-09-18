"""
Metrics module for TechContent Hub.

This module provides content metrics and analytics functionality including:
- Content metrics storage and retrieval
- Elasticsearch integration for metrics indexing
- Real-time metrics aggregations
- Campaign and creator analytics
- Role-based metrics access control

Key features:
- POST/PUT metrics for content
- GET metrics with permissions
- Campaign metrics aggregation
- Creator metrics aggregation
- Elasticsearch-powered analytics
"""

from .views import (
    content_metrics_view,
    get_campaign_metrics,
    get_creator_metrics,
)

from .serializers import (
    MetricsSerializer,
    ContentMetricsSerializer,
    ContentMetricsResponseSerializer,
)

__all__ = [
    'content_metrics_view',
    'get_campaign_metrics',
    'get_creator_metrics',
    'MetricsSerializer',
    'ContentMetricsSerializer',
    'ContentMetricsResponseSerializer',
]
