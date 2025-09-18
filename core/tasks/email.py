"""
Email tasks for TechContent Hub.

This module contains Celery tasks for sending emails and notifications
in the background to improve application performance.
"""

from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_notification_email(self, recipient_email, subject, template_name, context):
    """
    Send a notification email using a template.
    
    Args:
        recipient_email (str): Email address of the recipient
        subject (str): Email subject
        template_name (str): Name of the email template
        context (dict): Template context variables
    """
    try:
        # Render email content from template
        html_content = render_to_string(f'emails/{template_name}.html', context)
        text_content = render_to_string(f'emails/{template_name}.txt', context)
        
        # Send email
        send_mail(
            subject=subject,
            message=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient_email],
            html_message=html_content,
            fail_silently=False,
        )
        
        logger.info(f"Email sent successfully to {recipient_email}")
        return f"Email sent to {recipient_email}"
        
    except Exception as exc:
        logger.error(f"Failed to send email to {recipient_email}: {exc}")
        
        # Retry the task
        if self.request.retries < self.max_retries:
            raise self.retry(countdown=60 * (self.request.retries + 1), exc=exc)
        
        raise exc


@shared_task
def send_campaign_notification(campaign_id, notification_type):
    """
    Send campaign-related notifications to relevant users.
    
    Args:
        campaign_id (int): ID of the campaign
        notification_type (str): Type of notification (created, activated, etc.)
    """
    try:
        from core.models import Campaign, UserProfile
        
        campaign = Campaign.objects.select_related('company').get(id=campaign_id)
        
        # Get users to notify based on notification type
        if notification_type == 'created':
            # Notify company administrators
            users_to_notify = UserProfile.objects.filter(
                user__usercompany__company=campaign.company,
                user_type='administrator'
            )
        elif notification_type == 'activated':
            # Notify assigned creators
            users_to_notify = campaign.creators.all()
        else:
            logger.warning(f"Unknown notification type: {notification_type}")
            return
        
        # Send notifications
        for user_profile in users_to_notify:
            if hasattr(user_profile, 'user'):
                user = user_profile.user
            else:
                user = user_profile  # In case of User objects directly
            
            send_notification_email.delay(
                recipient_email=user.email,
                subject=f"Campaign {notification_type.title()}: {campaign.name}",
                template_name=f'campaign_{notification_type}',
                context={
                    'user': user,
                    'campaign': campaign,
                    'company': campaign.company,
                }
            )
        
        logger.info(f"Campaign notifications sent for {campaign.name} ({notification_type})")
        
    except Exception as exc:
        logger.error(f"Failed to send campaign notifications: {exc}")
        raise exc


@shared_task
def send_content_approval_notification(content_id, approval_status):
    """
    Send content approval notifications to creators.
    
    Args:
        content_id (int): ID of the content
        approval_status (str): New approval status
    """
    try:
        from core.models import Content
        
        content = Content.objects.select_related(
            'creator', 'campaign', 'campaign__company'
        ).get(id=content_id)
        
        if not content.creator:
            logger.warning(f"Content {content_id} has no creator to notify")
            return
        
        # Send notification to content creator
        send_notification_email.delay(
            recipient_email=content.creator.email,
            subject=f"Content {approval_status.title()}: {content.title}",
            template_name=f'content_{approval_status}',
            context={
                'user': content.creator,
                'content': content,
                'campaign': content.campaign,
                'company': content.campaign.company,
            }
        )
        
        logger.info(f"Content approval notification sent for {content.title}")
        
    except Exception as exc:
        logger.error(f"Failed to send content approval notification: {exc}")
        raise exc


@shared_task
def send_bulk_notification(recipient_list, subject, template_name, context):
    """
    Send bulk notifications to multiple recipients.
    
    Args:
        recipient_list (list): List of email addresses
        subject (str): Email subject
        template_name (str): Name of the email template
        context (dict): Template context variables
    """
    try:
        successful_sends = 0
        failed_sends = 0
        
        for email in recipient_list:
            try:
                send_notification_email.delay(email, subject, template_name, context)
                successful_sends += 1
            except Exception as exc:
                logger.error(f"Failed to queue email for {email}: {exc}")
                failed_sends += 1
        
        logger.info(f"Bulk notification queued: {successful_sends} successful, {failed_sends} failed")
        return f"Queued {successful_sends} emails, {failed_sends} failed"
        
    except Exception as exc:
        logger.error(f"Failed to send bulk notifications: {exc}")
        raise exc
