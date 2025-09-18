"""
Authentication module for TechContent Hub.

This module provides JWT-based authentication, user registration,
login, logout, and profile management functionality.

Key features:
- JWT token authentication
- User registration and login
- Role-based access control
- User profile management
"""

from .views import (
    login_view,
    register_view,
    profile_view,
    logout_view,
)

from .serializers import (
    UserRegisterSerializer,
    LoginSerializer,
    UserProfileSerializer,
)

__all__ = [
    'login_view',
    'register_view', 
    'profile_view',
    'logout_view',
    'UserRegisterSerializer',
    'LoginSerializer',
    'UserProfileSerializer',
]
