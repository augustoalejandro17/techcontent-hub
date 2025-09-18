"""
Elasticsearch integration for TechContent Hub.

This module provides Elasticsearch functionality for:
- Content metrics indexing and storage
- Real-time analytics and aggregations
- Search capabilities for content and campaigns

Key components:
- ContentMetrics: Document model for metrics storage
- Search utilities and helpers
- Aggregation functions for reporting
"""

from .models import ContentMetrics

__all__ = [
    'ContentMetrics',
]
