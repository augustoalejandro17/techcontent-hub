"""
Permissions package for TechContent Hub.

This package contains custom permission classes and role-based access control
functionality for the application.

Permission classes:
- IsAdministrator: Only administrators can access
- IsCreator: Only creators can access  
- IsBrand: Only brands can access
- IsOwnerOrAdmin: Owner of object or admin can access
- IsCompanyMember: Must be member of the same company

Role-based permissions:
- Administrator: Full access to everything
- Creator: Can manage own content and view assigned campaigns
- Brand: Can create campaigns and view own company data
"""

from .base import (
    IsAdministrator,
    IsCreator,
    IsBrand,
    IsOwnerOrAdmin,
    IsCompanyMember,
    IsCreatorOrAdmin,
    IsBrandOrAdmin,
)

__all__ = [
    'IsAdministrator',
    'IsCreator', 
    'IsBrand',
    'IsOwnerOrAdmin',
    'IsCompanyMember',
    'IsCreatorOrAdmin',
    'IsBrandOrAdmin',
]
