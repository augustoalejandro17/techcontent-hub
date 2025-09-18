"""
Base views and mixins for TechContent Hub.

This module contains common functionality that can be reused
across different API views and endpoints.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.pagination import PageNumberPagination
from django.contrib.sites.shortcuts import get_current_site
from core.permissions import IsAdministrator, IsCreator, IsBrand
import logging

logger = logging.getLogger(__name__)


class BaseAPIView(APIView):
    """
    Base API view with common functionality for all endpoints.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_user_profile(self):
        """Get the user profile for the current request."""
        try:
            return self.request.user.userprofile
        except AttributeError:
            return None
    
    def get_current_site(self):
        """Get the current site for multitenancy."""
        return get_current_site(self.request)
    
    def get_user_companies(self):
        """Get companies associated with the current user."""
        try:
            return self.request.user.usercompany_set.all()
        except AttributeError:
            return []
    
    def log_api_access(self, action, resource_id=None):
        """Log API access for auditing purposes."""
        user = getattr(self.request.user, 'username', 'anonymous')
        site = self.get_current_site()
        
        logger.info(
            f"API Access - User: {user}, Site: {site.name}, "
            f"Action: {action}, Resource: {resource_id}, "
            f"IP: {self.get_client_ip()}"
        )
    
    def get_client_ip(self):
        """Get the client IP address from the request."""
        x_forwarded_for = self.request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = self.request.META.get('REMOTE_ADDR')
        return ip
    
    def handle_exception(self, exc):
        """Custom exception handling with logging."""
        logger.error(
            f"API Exception - User: {getattr(self.request.user, 'username', 'anonymous')}, "
            f"Path: {self.request.path}, Exception: {exc}"
        )
        return super().handle_exception(exc)


class PermissionMixin:
    """
    Mixin for handling role-based permissions.
    """
    
    def check_user_type(self, required_types):
        """
        Check if the current user has one of the required user types.
        
        Args:
            required_types (list): List of allowed user types
            
        Returns:
            bool: True if user has required type
        """
        try:
            profile = self.request.user.userprofile
            return profile.user_type in required_types
        except AttributeError:
            return False
    
    def check_admin_permission(self):
        """Check if current user is an administrator."""
        return self.check_user_type(['administrator'])
    
    def check_creator_permission(self):
        """Check if current user is a creator."""
        return self.check_user_type(['creator'])
    
    def check_brand_permission(self):
        """Check if current user is a brand."""
        return self.check_user_type(['brand'])
    
    def check_creator_or_admin_permission(self):
        """Check if current user is a creator or administrator."""
        return self.check_user_type(['creator', 'administrator'])
    
    def check_brand_or_admin_permission(self):
        """Check if current user is a brand or administrator."""
        return self.check_user_type(['brand', 'administrator'])


class StandardResultsSetPagination(PageNumberPagination):
    """
    Standard pagination class for consistent pagination across the API.
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class PaginationMixin:
    """
    Mixin for adding pagination to list views.
    """
    
    pagination_class = StandardResultsSetPagination
    
    def paginate_queryset(self, queryset):
        """Paginate a queryset."""
        paginator = self.pagination_class()
        return paginator.paginate_queryset(queryset, self.request, view=self)
    
    def get_paginated_response(self, data):
        """Get paginated response."""
        paginator = self.pagination_class()
        return paginator.get_paginated_response(data)


class FilterMixin:
    """
    Mixin for adding common filtering functionality.
    """
    
    def filter_by_company(self, queryset):
        """Filter queryset by user's companies."""
        user_companies = self.get_user_companies()
        company_ids = [uc.company.id for uc in user_companies]
        
        # If user has companies, filter by them
        if company_ids:
            return queryset.filter(company__in=company_ids)
        
        # If no companies, return empty queryset (unless admin)
        if self.check_admin_permission():
            return queryset
        
        return queryset.none()
    
    def filter_by_creator(self, queryset):
        """Filter queryset by current user as creator."""
        if self.check_admin_permission():
            return queryset
        
        return queryset.filter(creator=self.request.user)
    
    def filter_by_date_range(self, queryset, date_field='created_at'):
        """Filter queryset by date range from query parameters."""
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if start_date:
            filter_kwargs = {f'{date_field}__gte': start_date}
            queryset = queryset.filter(**filter_kwargs)
        
        if end_date:
            filter_kwargs = {f'{date_field}__lte': end_date}
            queryset = queryset.filter(**filter_kwargs)
        
        return queryset


class BaseListCreateView(BaseAPIView, PermissionMixin, PaginationMixin, FilterMixin):
    """
    Base view for list and create operations.
    """
    
    model = None
    serializer_class = None
    create_serializer_class = None
    
    def get_queryset(self):
        """Get the base queryset for this view."""
        if self.model:
            return self.model.objects.all()
        return None
    
    def get_serializer_class(self, action='list'):
        """Get the appropriate serializer class."""
        if action == 'create' and self.create_serializer_class:
            return self.create_serializer_class
        return self.serializer_class
    
    def get(self, request, *args, **kwargs):
        """Handle GET requests for listing objects."""
        queryset = self.get_queryset()
        
        if queryset is None:
            return Response(
                {'error': 'No model or queryset defined'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Apply filters
        queryset = self.apply_filters(queryset)
        
        # Paginate
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer_class = self.get_serializer_class('list')
            serializer = serializer_class(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        # If no pagination
        serializer_class = self.get_serializer_class('list')
        serializer = serializer_class(queryset, many=True)
        return Response(serializer.data)
    
    def post(self, request, *args, **kwargs):
        """Handle POST requests for creating objects."""
        serializer_class = self.get_serializer_class('create')
        serializer = serializer_class(data=request.data)
        
        if serializer.is_valid():
            obj = serializer.save()
            self.log_api_access('CREATE', getattr(obj, 'id', None))
            
            # Return created object with list serializer
            response_serializer_class = self.get_serializer_class('list')
            response_serializer = response_serializer_class(obj)
            
            return Response(
                response_serializer.data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def apply_filters(self, queryset):
        """Apply common filters to the queryset. Override in subclasses."""
        return queryset
