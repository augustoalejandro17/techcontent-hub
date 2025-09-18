"""
Content models for TechContent Hub.

This module intentionally contains no models as content
functionality is handled through:

1. core.models.Content - Main content model
2. core.models.Category - Content categorization
3. core.models.Campaign - Content belongs to campaigns
4. User model - Content creators and approvers

The content app focuses on API views and serializers
for content management rather than defining additional models.
"""

# No models defined in this module.
# Content functionality uses:
# - core.models.Content (main content model)
# - core.models.Category (content categories)
# - core.models.Campaign (campaigns containing content)
# - django.contrib.auth.models.User (content creators)
