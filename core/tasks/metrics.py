"""
Metrics processing tasks for TechContent Hub.

This module contains Celery tasks for processing and aggregating
content metrics in the background.
"""

from celery import shared_task
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


@shared_task
def process_content_metrics(content_id, metrics_data):
    """
    Process and store content metrics in Elasticsearch.
    
    Args:
        content_id (str): UUID of the content
        metrics_data (dict): Metrics data to process
    """
    try:
        from integrations.elasticsearch.models import ContentMetrics
        
        # Create or update metrics document
        metrics_doc = ContentMetrics(
            meta={'id': f"{content_id}_{datetime.now().strftime('%Y%m%d')}"},
            content_id=str(content_id),
            **metrics_data
        )
        
        # Save to Elasticsearch
        metrics_doc.save()
        
        logger.info(f"Processed metrics for content {content_id}")
        return f"Metrics processed for content {content_id}"
        
    except Exception as exc:
        logger.error(f"Failed to process metrics for content {content_id}: {exc}")
        raise exc


@shared_task
def aggregate_campaign_metrics(campaign_id):
    """
    Aggregate metrics for all content in a campaign.
    
    Args:
        campaign_id (str): UUID of the campaign
    """
    try:
        from integrations.elasticsearch.models import ContentMetrics
        
        # Get aggregated metrics for the campaign
        aggregated_data = ContentMetrics.get_campaign_metrics(campaign_id)
        
        logger.info(f"Aggregated metrics for campaign {campaign_id}")
        return aggregated_data
        
    except Exception as exc:
        logger.error(f"Failed to aggregate metrics for campaign {campaign_id}: {exc}")
        raise exc


@shared_task
def cleanup_old_metrics(days_to_keep=90):
    """
    Clean up old metrics data from Elasticsearch.
    
    Args:
        days_to_keep (int): Number of days to keep metrics data
    """
    try:
        from integrations.elasticsearch.models import ContentMetrics
        from elasticsearch_dsl import Search
        
        # Calculate cutoff date
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        # Search for old documents
        s = Search(using=ContentMetrics._get_connection(), index=ContentMetrics._index._name)
        s = s.filter('range', timestamp={'lt': cutoff_date})
        
        # Delete old documents
        deleted_count = s.delete()
        
        logger.info(f"Cleaned up {deleted_count} old metrics documents")
        return f"Deleted {deleted_count} old metrics documents"
        
    except Exception as exc:
        logger.error(f"Failed to cleanup old metrics: {exc}")
        raise exc


@shared_task
def generate_daily_metrics_report():
    """
    Generate daily metrics report for all campaigns.
    """
    try:
        from core.models import Campaign
        from integrations.elasticsearch.models import ContentMetrics
        
        # Get all active campaigns
        active_campaigns = Campaign.objects.filter(status=2)  # Active status
        
        report_data = {}
        
        for campaign in active_campaigns:
            try:
                metrics = ContentMetrics.get_campaign_metrics(str(campaign.id))
                report_data[str(campaign.id)] = {
                    'name': campaign.name,
                    'metrics': metrics
                }
            except Exception as exc:
                logger.error(f"Failed to get metrics for campaign {campaign.id}: {exc}")
                continue
        
        logger.info(f"Generated daily metrics report for {len(report_data)} campaigns")
        return report_data
        
    except Exception as exc:
        logger.error(f"Failed to generate daily metrics report: {exc}")
        raise exc
