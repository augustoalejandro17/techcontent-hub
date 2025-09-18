"""
Views package for TechContent Hub core functionality.

This package contains base views and mixins that can be reused
across different API modules for common functionality.

Base views and mixins:
- BaseAPIView: Common functionality for all API views
- PermissionMixin: Role-based permission handling
- PaginationMixin: Consistent pagination across endpoints
- FilterMixin: Common filtering functionality
"""

from .base import (
    BaseAPIView,
    PermissionMixin,
    PaginationMixin,
    FilterMixin,
)

__all__ = [
    'BaseAPIView',
    'PermissionMixin',
    'PaginationMixin', 
    'FilterMixin',
]
