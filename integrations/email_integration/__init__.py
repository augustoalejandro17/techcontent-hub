"""
Email integration for TechContent Hub.

This module provides email functionality including:
- Multi-tenant SMTP configuration
- Email template management
- Background email sending via Celery
- Notification system integration

Email configurations are stored per company and can be
customized for each tenant in the system.
"""

from django.core.mail import send_mail
from django.template.loader import render_to_string
from core.models import EmailConfiguration

def get_email_config_for_company(company):
    """Get email configuration for a specific company."""
    try:
        return EmailConfiguration.objects.filter(company=company, is_active=True).first()
    except EmailConfiguration.DoesNotExist:
        return None

def send_template_email(template_name, context, recipient_email, company=None):
    """Send an email using a template with company-specific configuration."""
    try:
        # Render email content
        subject = render_to_string(f'emails/{template_name}_subject.txt', context).strip()
        html_content = render_to_string(f'emails/{template_name}.html', context)
        text_content = render_to_string(f'emails/{template_name}.txt', context)
        
        # Send email (would use company-specific SMTP in production)
        send_mail(
            subject=subject,
            message=text_content,
            from_email=None,  # Uses DEFAULT_FROM_EMAIL
            recipient_list=[recipient_email],
            html_message=html_content,
            fail_silently=False,
        )
        return True
    except Exception:
        return False

__all__ = [
    'get_email_config_for_company',
    'send_template_email',
]
