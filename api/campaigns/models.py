"""
Campaign models for TechContent Hub.

This module intentionally contains no models as campaign
functionality is handled through:

1. core.models.Campaign - Main campaign model
2. core.models.CampaignCreator - Campaign-creator relationships
3. core.models.Content - Content associated with campaigns

The campaigns app focuses on API views and serializers
for campaign management rather than defining additional models.
"""

# No models defined in this module.
# Campaign functionality uses:
# - core.models.Campaign (main campaign model)
# - core.models.CampaignCreator (many-to-many through model)
# - core.models.Content (content associated with campaigns)
