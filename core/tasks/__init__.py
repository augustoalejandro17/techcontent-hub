"""
Tasks package for TechContent Hub core functionality.

This package contains Celery tasks for background processing including:
- Email sending tasks
- Metrics processing tasks  
- Data synchronization tasks
- Cleanup and maintenance tasks

Task categories:
- email.py: Email sending and notification tasks
- metrics.py: Metrics processing and aggregation tasks
- maintenance.py: Cleanup and maintenance tasks
"""

from .email import (
    send_notification_email,
    send_campaign_notification,
    send_content_approval_notification,
)

from .metrics import (
    process_content_metrics,
    aggregate_campaign_metrics,
    cleanup_old_metrics,
)

from .maintenance import (
    cleanup_expired_tokens,
    backup_database,
    optimize_elasticsearch_indices,
)

__all__ = [
    # Email tasks
    'send_notification_email',
    'send_campaign_notification', 
    'send_content_approval_notification',
    
    # Metrics tasks
    'process_content_metrics',
    'aggregate_campaign_metrics',
    'cleanup_old_metrics',
    
    # Maintenance tasks
    'cleanup_expired_tokens',
    'backup_database',
    'optimize_elasticsearch_indices',
]
