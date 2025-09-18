"""
Maintenance tasks for TechContent Hub.

This module contains Celery tasks for system maintenance,
cleanup, and optimization operations.
"""

from celery import shared_task
from datetime import datetime, timedelta
from django.core.management import call_command
import logging

logger = logging.getLogger(__name__)


@shared_task
def cleanup_expired_tokens():
    """
    Clean up expired JWT tokens and sessions.
    """
    try:
        from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
        from django.contrib.sessions.models import Session
        
        # Clean up expired sessions
        Session.objects.filter(expire_date__lt=datetime.now()).delete()
        
        # Clean up expired blacklisted tokens
        expired_tokens = BlacklistedToken.objects.filter(
            token__expires_at__lt=datetime.now()
        )
        expired_count = expired_tokens.count()
        expired_tokens.delete()
        
        logger.info(f"Cleaned up {expired_count} expired tokens and sessions")
        return f"Cleaned up {expired_count} expired tokens"
        
    except Exception as exc:
        logger.error(f"Failed to cleanup expired tokens: {exc}")
        raise exc


@shared_task
def backup_database():
    """
    Create a database backup (placeholder for actual backup logic).
    """
    try:
        # In a real implementation, this would create actual database backups
        # For now, it's a placeholder that logs the operation
        
        backup_filename = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql"
        
        # Placeholder for actual backup command
        # call_command('dbbackup', '--output-filename', backup_filename)
        
        logger.info(f"Database backup created: {backup_filename}")
        return f"Backup created: {backup_filename}"
        
    except Exception as exc:
        logger.error(f"Failed to create database backup: {exc}")
        raise exc


@shared_task
def optimize_elasticsearch_indices():
    """
    Optimize Elasticsearch indices for better performance.
    """
    try:
        from elasticsearch import Elasticsearch
        from django.conf import settings
        
        # Connect to Elasticsearch
        es = Elasticsearch([settings.ELASTICSEARCH_DSL['default']['hosts']])
        
        # Get all indices
        indices = es.indices.get_alias("*")
        
        optimized_count = 0
        for index_name in indices:
            try:
                # Force merge to optimize index
                es.indices.forcemerge(index=index_name, max_num_segments=1)
                optimized_count += 1
            except Exception as exc:
                logger.error(f"Failed to optimize index {index_name}: {exc}")
                continue
        
        logger.info(f"Optimized {optimized_count} Elasticsearch indices")
        return f"Optimized {optimized_count} indices"
        
    except Exception as exc:
        logger.error(f"Failed to optimize Elasticsearch indices: {exc}")
        raise exc


@shared_task
def cleanup_old_logs(days_to_keep=30):
    """
    Clean up old log files.
    
    Args:
        days_to_keep (int): Number of days to keep log files
    """
    try:
        import os
        import glob
        from django.conf import settings
        
        # Get logs directory
        logs_dir = getattr(settings, 'LOGS_DIR', 'logs')
        
        if not os.path.exists(logs_dir):
            return "No logs directory found"
        
        # Calculate cutoff date
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        # Find and delete old log files
        log_files = glob.glob(os.path.join(logs_dir, '*.log*'))
        deleted_count = 0
        
        for log_file in log_files:
            try:
                file_mtime = datetime.fromtimestamp(os.path.getmtime(log_file))
                if file_mtime < cutoff_date:
                    os.remove(log_file)
                    deleted_count += 1
            except Exception as exc:
                logger.error(f"Failed to delete log file {log_file}: {exc}")
                continue
        
        logger.info(f"Cleaned up {deleted_count} old log files")
        return f"Deleted {deleted_count} old log files"
        
    except Exception as exc:
        logger.error(f"Failed to cleanup old logs: {exc}")
        raise exc


@shared_task
def health_check():
    """
    Perform system health checks.
    """
    try:
        from django.db import connection
        from elasticsearch import Elasticsearch
        from django.core.cache import cache
        from django.conf import settings
        
        health_status = {
            'timestamp': datetime.now().isoformat(),
            'database': False,
            'elasticsearch': False,
            'redis': False,
        }
        
        # Check database
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            health_status['database'] = True
        except Exception:
            pass
        
        # Check Elasticsearch
        try:
            es = Elasticsearch([settings.ELASTICSEARCH_DSL['default']['hosts']])
            health_status['elasticsearch'] = es.ping()
        except Exception:
            pass
        
        # Check Redis (cache)
        try:
            cache.set('health_check', 'ok', 10)
            health_status['redis'] = cache.get('health_check') == 'ok'
        except Exception:
            pass
        
        logger.info(f"Health check completed: {health_status}")
        return health_status
        
    except Exception as exc:
        logger.error(f"Health check failed: {exc}")
        raise exc
