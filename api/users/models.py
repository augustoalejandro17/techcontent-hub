"""
User models for TechContent Hub.

This module intentionally contains no models as user
functionality is handled through:

1. django.contrib.auth.models.User - Django's built-in user model
2. core.models.UserProfile - Extended user profile information
3. core.models.UserCompany - User-company relationships

The users app focuses on API views and serializers
for user management beyond authentication rather than
defining additional models.
"""

# No models defined in this module.
# User functionality uses:
# - django.contrib.auth.models.User (built-in user model)
# - core.models.UserProfile (extended user information)
# - core.models.UserCompany (user-company relationships)
