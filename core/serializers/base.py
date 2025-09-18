"""
Base serializers for TechContent Hub core models.

This module contains serializers for the main core models that can be
reused across different API endpoints and modules.
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from core.models import (
    TimestampedModel,
    Company,
    CompanyConfiguration,
    UserProfile,
    Campaign,
    Content,
    Category,
)


class TimestampedModelSerializer(serializers.ModelSerializer):
    """
    Base serializer for models that inherit from TimestampedModel.
    Automatically includes created_at and updated_at fields.
    """
    
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    
    class Meta:
        abstract = True


class CompanySerializer(TimestampedModelSerializer):
    """
    Serializer for Company model with basic information.
    """
    
    class Meta:
        model = Company
        fields = [
            'id', 'name', 'website', 'phone', 'address',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for UserProfile with user information.
    """
    
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'user_type', 'phone', 'bio', 'avatar', 'is_active'
        ]
        read_only_fields = ['id', 'username', 'email']


class CategorySerializer(TimestampedModelSerializer):
    """
    Serializer for Category model.
    """
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CampaignSerializer(TimestampedModelSerializer):
    """
    Serializer for Campaign model with related data.
    """
    
    company_name = serializers.CharField(source='company.name', read_only=True)
    creators_count = serializers.SerializerMethodField()
    content_count = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Campaign
        fields = [
            'id', 'name', 'description', 'status', 'status_display',
            'start_date', 'end_date', 'budget', 'company', 'company_name',
            'creators_count', 'content_count', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'company_name', 'creators_count', 'content_count',
            'status_display', 'created_at', 'updated_at'
        ]
    
    def get_creators_count(self, obj):
        """Get the number of creators assigned to this campaign."""
        return obj.creators.count()
    
    def get_content_count(self, obj):
        """Get the number of content pieces in this campaign."""
        return obj.content_set.count()


class ContentSerializer(TimestampedModelSerializer):
    """
    Serializer for Content model with related data.
    """
    
    creator_name = serializers.SerializerMethodField()
    campaign_name = serializers.CharField(source='campaign.name', read_only=True)
    categories = CategorySerializer(many=True, read_only=True)
    approval_status_display = serializers.CharField(
        source='get_approval_status_display', read_only=True
    )
    
    class Meta:
        model = Content
        fields = [
            'id', 'title', 'description', 'url', 'content_type',
            'approval_status', 'approval_status_display', 'notes',
            'creator', 'creator_name', 'campaign', 'campaign_name',
            'categories', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'creator_name', 'campaign_name', 'categories',
            'approval_status_display', 'created_at', 'updated_at'
        ]
    
    def get_creator_name(self, obj):
        """Get the creator's full name or username."""
        if obj.creator:
            full_name = f"{obj.creator.first_name} {obj.creator.last_name}".strip()
            return full_name if full_name else obj.creator.username
        return None


class ContentCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new content.
    """
    
    categories = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        many=True,
        required=False
    )
    
    class Meta:
        model = Content
        fields = [
            'title', 'description', 'url', 'content_type',
            'campaign', 'categories', 'notes'
        ]
    
    def create(self, validated_data):
        categories = validated_data.pop('categories', [])
        content = Content.objects.create(**validated_data)
        content.categories.set(categories)
        return content
