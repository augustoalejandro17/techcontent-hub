"""
Base permission classes for TechContent Hub.

This module contains the core permission classes used throughout the application
for role-based access control and object-level permissions.
"""

from rest_framework import permissions
from core.models import UserProfile


class IsAdministrator(permissions.BasePermission):
    """
    Permission that only allows administrators to access.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        try:
            profile = request.user.userprofile
            return profile.user_type == 'administrator'
        except UserProfile.DoesNotExist:
            return False


class IsCreator(permissions.BasePermission):
    """
    Permission that only allows creators to access.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        try:
            profile = request.user.userprofile
            return profile.user_type == 'creator'
        except UserProfile.DoesNotExist:
            return False


class IsBrand(permissions.BasePermission):
    """
    Permission that only allows brands to access.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        try:
            profile = request.user.userprofile
            return profile.user_type == 'brand'
        except UserProfile.DoesNotExist:
            return False


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permission that allows access to object owner or administrators.
    """
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        try:
            profile = request.user.userprofile
            
            # Administrators can access anything
            if profile.user_type == 'administrator':
                return True
            
            # Check if user is the owner of the object
            if hasattr(obj, 'user') and obj.user == request.user:
                return True
            
            if hasattr(obj, 'creator') and obj.creator == request.user:
                return True
                
            return False
        except UserProfile.DoesNotExist:
            return False


class IsCompanyMember(permissions.BasePermission):
    """
    Permission that only allows members of the same company to access.
    """
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        try:
            user_companies = request.user.usercompany_set.values_list('company', flat=True)
            
            # Check if object belongs to user's company
            if hasattr(obj, 'company') and obj.company.id in user_companies:
                return True
            
            # For campaigns, check through company relationship
            if hasattr(obj, 'company_id') and obj.company_id in user_companies:
                return True
                
            return False
        except Exception:
            return False


class IsCreatorOrAdmin(permissions.BasePermission):
    """
    Permission that allows creators and administrators to access.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        try:
            profile = request.user.userprofile
            return profile.user_type in ['creator', 'administrator']
        except UserProfile.DoesNotExist:
            return False


class IsBrandOrAdmin(permissions.BasePermission):
    """
    Permission that allows brands and administrators to access.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        try:
            profile = request.user.userprofile
            return profile.user_type in ['brand', 'administrator']
        except UserProfile.DoesNotExist:
            return False
