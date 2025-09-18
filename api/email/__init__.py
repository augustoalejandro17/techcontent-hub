"""
Email integration module for TechContent Hub.

This module provides email-related API functionality including:
- Multi-tenant email configuration
- SMTP settings per company
- Email template management
- Notification system integration

Currently, email configuration is handled through:
- core.models.EmailConfiguration (SMTP settings per company)
- Django admin interface for configuration
- Background email sending via Celery

Future implementations may include:
- Email template CRUD operations
- Email sending API endpoints
- Email analytics and tracking
- Webhook handling for email events
"""

# Email functionality is currently handled through:
# - core.models.EmailConfiguration (per-tenant SMTP settings)
# - Django admin interface for email configuration
# - Celery tasks for background email processing
# API endpoints for email management will be implemented in future versions.

__all__ = []
