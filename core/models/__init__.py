"""
Models package for TechContent Hub core functionality.

This package organizes models into logical groups for better maintainability.
All models are also available in the main models.py file for backwards compatibility.

Model organization:
- base.py: Base models and common fields
- company.py: Company, configuration, and email models  
- user.py: User profile and relationship models
- content.py: Campaign, content, and category models
"""

# For now, import everything from the main models.py
# In the future, models can be split into separate files
from ..models import *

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
