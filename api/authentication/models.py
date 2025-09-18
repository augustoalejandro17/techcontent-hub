"""
Authentication models for TechContent Hub.

This module intentionally contains no models as authentication
functionality is handled through:

1. Django's built-in User model (django.contrib.auth.models.User)
2. UserProfile model defined in core.models
3. JWT token management via djangorestframework-simplejwt

The authentication app focuses on views, serializers, and URL routing
rather than defining additional models.
"""

# No models defined in this module.
# Authentication uses:
# - django.contrib.auth.models.User (built-in)
# - core.models.UserProfile (custom profile extension)
# - JWT tokens managed by djangorestframework-simplejwt
