"""
Company models for TechContent Hub.

This module intentionally contains no models as company
functionality is handled through:

1. core.models.Company - Main company model
2. core.models.CompanyConfiguration - Company settings and branding
3. core.models.EmailConfiguration - SMTP settings per company
4. core.models.UserCompany - User-company relationships

The companies app focuses on API views and serializers
for company management rather than defining additional models.
"""

# No models defined in this module.
# Company functionality uses:
# - core.models.Company (main company model)
# - core.models.CompanyConfiguration (company settings)
# - core.models.EmailConfiguration (email settings per company)
# - core.models.UserCompany (user-company relationships)
