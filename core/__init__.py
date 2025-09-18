"""
Core module for TechContent Hub.

This is the heart of the application containing all the main models,
business logic, and core functionality.

Key components:
- Models: All database models (User profiles, Companies, Campaigns, Content)
- Business Logic: Core business rules and validations
- Permissions: Role-based access control
- Tasks: Background task definitions
- Utilities: Common helper functions

This module serves as the foundation for all API modules.
"""

# Import all models for easy access
from .models import (
    # Base models
    TimestampedModel,
    Currency,
    Language, 
    Country,
    
    # Company models
    Company,
    CompanyConfiguration,
    EmailConfiguration,
    
    # User models
    UserProfile,
    UserCompany,
    
    # Content models
    Category,
    Campaign,
    CampaignCreator,
    Content,
)

__version__ = "1.0.0"
__author__ = "TechContent Hub Team"

# Core models available for import
__all__ = [
    # Base models
    'TimestampedModel',
    'Currency',
    'Language',
    'Country',
    
    # Company models  
    'Company',
    'CompanyConfiguration',
    'EmailConfiguration',
    
    # User models
    'UserProfile', 
    'UserCompany',
    
    # Content models
    'Category',
    'Campaign',
    'CampaignCreator', 
    'Content',
]
