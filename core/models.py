"""
Core models for the TechContent Hub application.

This module contains the main data models that represent the core business entities:
- UserProfile: Extended user information
- Company: Company/Brand information
- CompanyConfiguration: Site configuration per company
- EmailConfiguration: Email settings per company
- Campaign: Marketing campaigns
- Content: Content created for campaigns
- Category: Content and campaign categorization
- Currency, Language, Country: Reference data models
"""

import uuid
from django.db import models
from django.contrib.auth.models import User
from django.contrib.sites.models import Site
from django.core.validators import MinValueValidator, MaxValueValidator
from phonenumber_field.modelfields import PhoneNumberField
from django.utils import timezone


class TimestampedModel(models.Model):
    """
    Abstract base class that provides self-updating 'created_at' and 'updated_at' fields.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Currency(TimestampedModel):
    """Model for supported currencies."""
    code = models.CharField(max_length=3, unique=True, help_text="ISO 4217 currency code")
    name = models.CharField(max_length=100)
    symbol = models.CharField(max_length=5)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Currencies"
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"


class Language(TimestampedModel):
    """Model for supported languages."""
    code = models.CharField(max_length=5, unique=True, help_text="ISO 639-1 language code")
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"


class Country(TimestampedModel):
    """Model for supported countries."""
    code = models.CharField(max_length=2, unique=True, help_text="ISO 3166-1 alpha-2 country code")
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Countries"
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"


class Company(TimestampedModel):
    """Model representing companies/brands in the system."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    legal_name = models.CharField(max_length=200, help_text="Official legal name of the company")
    email = models.EmailField()
    phone = PhoneNumberField(blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    
    # Address information
    address_line_1 = models.CharField(max_length=200, blank=True)
    address_line_2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Status and relationships
    is_active = models.BooleanField(default=True)
    site = models.ForeignKey(Site, on_delete=models.CASCADE, help_text="Associated site for multitenancy")
    
    # Many-to-many relationship with users
    users = models.ManyToManyField(User, through='UserCompany', related_name='companies')

    class Meta:
        verbose_name_plural = "Companies"
        ordering = ['name']

    def __str__(self):
        return self.name


class CompanyConfiguration(TimestampedModel):
    """
    Configuration settings for each company (tenant).
    One-to-one relationship with Company.
    """
    
    company = models.OneToOneField(Company, on_delete=models.CASCADE, related_name='configuration')
    
    # Required fields
    name = models.CharField(max_length=200, help_text="Display name for the site")
    primary_logo_url = models.URLField(help_text="URL to the primary logo")
    favicon_url = models.URLField(help_text="URL to the favicon")
    resume_banner_url = models.URLField(help_text="URL to the site banner")
    send_email = models.BooleanField(default=True, help_text="Enable/disable email sending")
    
    # Optional fields
    secondary_logo_url = models.URLField(blank=True, null=True, help_text="URL to secondary logo")
    mobile_logo_url = models.URLField(blank=True, null=True, help_text="URL to mobile logo")
    primary_color = models.CharField(max_length=7, blank=True, null=True, help_text="Primary brand color (hex)")
    secondary_color = models.CharField(max_length=7, blank=True, null=True, help_text="Secondary brand color (hex)")
    tertiary_color = models.CharField(max_length=7, blank=True, null=True, help_text="Tertiary brand color (hex)")
    currency = models.ForeignKey(Currency, on_delete=models.SET_NULL, null=True, blank=True)
    language = models.ForeignKey(Language, on_delete=models.SET_NULL, null=True, blank=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Configuration for {self.company.name}"


class EmailConfiguration(TimestampedModel):
    """
    Email configuration settings for companies.
    Multiple configurations allowed per company.
    """
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='email_configurations')
    
    # Configuration identification
    name = models.CharField(max_length=100, help_text="Name for this email configuration")
    is_default = models.BooleanField(default=False, help_text="Use as default email configuration")
    
    # SMTP settings
    host = models.CharField(max_length=200, help_text="SMTP server host")
    port = models.PositiveIntegerField(default=587, help_text="SMTP server port")
    username = models.CharField(max_length=200, help_text="SMTP username")
    password = models.CharField(max_length=200, help_text="SMTP password")
    
    # Security settings
    use_tls = models.BooleanField(default=True, help_text="Use TLS encryption")
    use_ssl = models.BooleanField(default=False, help_text="Use SSL encryption")
    timeout = models.PositiveIntegerField(default=30, help_text="Connection timeout in seconds")
    
    # Email settings
    from_email = models.EmailField(help_text="Default from email address")
    from_name = models.CharField(max_length=100, blank=True, help_text="Default from name")
    
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ['company', 'name']

    def __str__(self):
        return f"{self.company.name} - {self.name}"


class UserProfile(TimestampedModel):
    """
    Extended user profile information.
    One-to-one relationship with Django User model.
    """
    
    USER_TYPE_CHOICES = [
        ('creator', 'Creator'),
        ('brand', 'Brand'),
        ('admin', 'Administrator'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES)
    
    # Contact information
    phone = PhoneNumberField(blank=True, null=True)
    bio = models.TextField(blank=True, help_text="User biography")
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)
    
    # Social media links
    twitter_url = models.URLField(blank=True, null=True)
    instagram_url = models.URLField(blank=True, null=True)
    linkedin_url = models.URLField(blank=True, null=True)
    youtube_url = models.URLField(blank=True, null=True)
    tiktok_url = models.URLField(blank=True, null=True)
    website_url = models.URLField(blank=True, null=True)
    
    # Settings
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} ({self.user_type})"


class UserCompany(TimestampedModel):
    """
    Through model for User-Company many-to-many relationship.
    Allows tracking when users joined companies and their roles.
    """
    
    ROLE_CHOICES = [
        ('owner', 'Owner'),
        ('admin', 'Administrator'),
        ('manager', 'Manager'),
        ('member', 'Member'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ['user', 'company']

    def __str__(self):
        return f"{self.user.username} - {self.company.name} ({self.role})"


class Category(TimestampedModel):
    """Model for categorizing content and campaigns."""
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


class Campaign(TimestampedModel):
    """Model representing marketing campaigns."""
    
    CAMPAIGN_STATUS_CHOICES = [
        (1, 'Draft'),
        (2, 'Active'),
        (3, 'Paused'),
        (4, 'Finished'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField()
    
    # Campaign details
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    budget = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    currency = models.ForeignKey(Currency, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Status and relationships
    status = models.IntegerField(choices=CAMPAIGN_STATUS_CHOICES, default=1)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='campaigns')
    
    # Many-to-many relationships
    creators = models.ManyToManyField(
        User, 
        through='CampaignCreator', 
        through_fields=('campaign', 'creator'),
        related_name='assigned_campaigns'
    )
    categories = models.ManyToManyField(Category, blank=True, related_name='campaigns')
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.company.name}"

    @property
    def is_active(self):
        """Check if campaign is currently active."""
        return self.status == 2 and self.start_date <= timezone.now() <= self.end_date


class CampaignCreator(TimestampedModel):
    """
    Through model for Campaign-Creator many-to-many relationship.
    Tracks when creators were assigned to campaigns.
    """
    
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE)
    creator = models.ForeignKey(User, on_delete=models.CASCADE)
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_creators')
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ['campaign', 'creator']

    def __str__(self):
        return f"{self.creator.username} - {self.campaign.name}"


class Content(TimestampedModel):
    """Model representing content created for campaigns."""
    
    CONTENT_TYPE_CHOICES = [
        ('image', 'Image'),
        ('video', 'Video'),
        ('article', 'Article'),
        ('social_post', 'Social Media Post'),
        ('blog_post', 'Blog Post'),
        ('infographic', 'Infographic'),
        ('other', 'Other'),
    ]
    
    APPROVAL_STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('revision_requested', 'Revision Requested'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField()
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES)
    url = models.URLField(help_text="URL to the content")
    
    # File upload (optional, for direct uploads)
    file = models.FileField(upload_to='content/', blank=True, null=True)
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    
    # Relationships
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='content')
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_content')
    
    # Approval workflow
    approval_status = models.CharField(max_length=20, choices=APPROVAL_STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_content')
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    
    # Categorization
    categories = models.ManyToManyField(Category, blank=True, related_name='content')
    
    # Metadata
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    shares_count = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.campaign.name}"

    def approve(self, approved_by_user):
        """Approve the content."""
        self.approval_status = 'approved'
        self.approved_by = approved_by_user
        self.approved_at = timezone.now()
        self.save()

    def reject(self, reason=""):
        """Reject the content."""
        self.approval_status = 'rejected'
        self.rejection_reason = reason
        self.approved_by = None
        self.approved_at = None
        self.save()
