"""
Elasticsearch models for content metrics.

This module defines the Elasticsearch document structure for storing
content metrics as specified in the requirements.
"""

from elasticsearch_dsl import Document, Text, Keyword, Integer, Date, Nested, Object
from elasticsearch_dsl.connections import connections
from django.conf import settings
from datetime import datetime
import uuid


# Configure Elasticsearch connection
def configure_elasticsearch():
    """Configure Elasticsearch connection using Django settings."""
    connections.create_connection(
        hosts=[settings.ELASTICSEARCH_DSL['default']['hosts']],
        timeout=20,
        http_auth=None,
        use_ssl=False,
        verify_certs=False,
    )


class ContentMetrics(Document):
    """
    Elasticsearch document for content metrics.
    
    Structure as specified in requirements:
    {
        "content_id": "uuid_del_contenido",
        "campaign_id": "uuid_de_la_campaña", 
        "creator_id": "uuid_del_creador",
        "company_id": "uuid_de_la_empresa",
        "site_id": "id_del_sitio",
        "metrics": {
            "views": 1500,
            "likes": 250,
            "shares": 75,
            "comments": 45
        },
        "content_info": {
            "title": "Título del contenido",
            "type": "video",
            "url": "https://example.com/content"
        },
        "timestamp": "2024-01-15T10:30:00Z",
        "updated_at": "2024-01-15T10:30:00Z"
    }
    """
    
    # Main identifiers
    content_id = Keyword(required=True)
    campaign_id = Keyword(required=True)
    creator_id = Keyword(required=True)
    company_id = Keyword(required=True)
    site_id = Keyword(required=True)
    
    # Metrics object
    metrics = Object(
        properties={
            'views': Integer(required=True),
            'likes': Integer(required=True),
            'shares': Integer(required=True),
            'comments': Integer(required=True),
        }
    )
    
    # Content information object
    content_info = Object(
        properties={
            'title': Text(required=True),
            'type': Keyword(required=True),
            'url': Text(required=True),
        }
    )
    
    # Timestamps
    timestamp = Date(required=True)
    updated_at = Date(required=True)
    
    class Index:
        name = 'content_metrics'
        settings = {
            'number_of_shards': 1,
            'number_of_replicas': 0,
            'analysis': {
                'analyzer': {
                    'content_analyzer': {
                        'type': 'standard',
                        'stopwords': '_english_'
                    }
                }
            }
        }

    def save(self, **kwargs):
        """Override save to set updated_at timestamp."""
        self.updated_at = datetime.utcnow()
        if not self.timestamp:
            self.timestamp = datetime.utcnow()
        return super().save(**kwargs)

    @classmethod
    def create_or_update_metrics(cls, content_id, campaign_id, creator_id, 
                                company_id, site_id, metrics_data, content_info):
        """
        Create or update content metrics.
        
        Args:
            content_id: UUID of the content
            campaign_id: UUID of the campaign
            creator_id: UUID of the creator
            company_id: UUID of the company
            site_id: ID of the site
            metrics_data: Dict with views, likes, shares, comments
            content_info: Dict with title, type, url
            
        Returns:
            ContentMetrics instance
        """
        # Try to get existing document
        try:
            doc = cls.get(id=content_id)
            # Update existing document
            doc.metrics.views = metrics_data.get('views', 0)
            doc.metrics.likes = metrics_data.get('likes', 0)
            doc.metrics.shares = metrics_data.get('shares', 0)
            doc.metrics.comments = metrics_data.get('comments', 0)
            doc.content_info.title = content_info.get('title', '')
            doc.content_info.type = content_info.get('type', '')
            doc.content_info.url = content_info.get('url', '')
        except:
            # Create new document
            doc = cls(
                meta={'id': content_id},
                content_id=content_id,
                campaign_id=campaign_id,
                creator_id=creator_id,
                company_id=company_id,
                site_id=site_id,
                metrics={
                    'views': metrics_data.get('views', 0),
                    'likes': metrics_data.get('likes', 0),
                    'shares': metrics_data.get('shares', 0),
                    'comments': metrics_data.get('comments', 0),
                },
                content_info={
                    'title': content_info.get('title', ''),
                    'type': content_info.get('type', ''),
                    'url': content_info.get('url', ''),
                }
            )
        
        doc.save()
        return doc

    @classmethod
    def get_campaign_metrics(cls, campaign_id):
        """
        Get aggregated metrics for a campaign.
        
        Args:
            campaign_id: UUID of the campaign
            
        Returns:
            Dict with aggregated metrics
        """
        search = cls.search().filter('term', campaign_id=campaign_id)
        
        # Add aggregations
        search.aggs.metric('total_views', 'sum', field='metrics.views')
        search.aggs.metric('total_likes', 'sum', field='metrics.likes')
        search.aggs.metric('total_shares', 'sum', field='metrics.shares')
        search.aggs.metric('total_comments', 'sum', field='metrics.comments')
        search.aggs.metric('content_count', 'value_count', field='content_id')
        search.aggs.metric('creator_count', 'cardinality', field='creator_id')
        
        response = search.execute()
        
        return {
            'campaign_id': campaign_id,
            'total_views': response.aggregations.total_views.value or 0,
            'total_likes': response.aggregations.total_likes.value or 0,
            'total_shares': response.aggregations.total_shares.value or 0,
            'total_comments': response.aggregations.total_comments.value or 0,
            'content_count': response.aggregations.content_count.value or 0,
            'creator_count': response.aggregations.creator_count.value or 0,
        }

    @classmethod
    def get_creator_metrics(cls, creator_id):
        """
        Get aggregated metrics for a creator.
        
        Args:
            creator_id: UUID of the creator
            
        Returns:
            Dict with aggregated metrics
        """
        search = cls.search().filter('term', creator_id=creator_id)
        
        # Add aggregations
        search.aggs.metric('total_views', 'sum', field='metrics.views')
        search.aggs.metric('total_likes', 'sum', field='metrics.likes')
        search.aggs.metric('total_shares', 'sum', field='metrics.shares')
        search.aggs.metric('total_comments', 'sum', field='metrics.comments')
        search.aggs.metric('content_count', 'value_count', field='content_id')
        search.aggs.metric('campaign_count', 'cardinality', field='campaign_id')
        
        response = search.execute()
        
        return {
            'creator_id': creator_id,
            'total_views': response.aggregations.total_views.value or 0,
            'total_likes': response.aggregations.total_likes.value or 0,
            'total_shares': response.aggregations.total_shares.value or 0,
            'total_comments': response.aggregations.total_comments.value or 0,
            'content_count': response.aggregations.content_count.value or 0,
            'campaign_count': response.aggregations.campaign_count.value or 0,
        }

    @classmethod
    def get_content_metrics(cls, content_id):
        """
        Get metrics for specific content.
        
        Args:
            content_id: UUID of the content
            
        Returns:
            Dict with content metrics or None if not found
        """
        try:
            doc = cls.get(id=content_id)
            return {
                'content_id': doc.content_id,
                'campaign_id': doc.campaign_id,
                'creator_id': doc.creator_id,
                'company_id': doc.company_id,
                'site_id': doc.site_id,
                'metrics': {
                    'views': doc.metrics.views,
                    'likes': doc.metrics.likes,
                    'shares': doc.metrics.shares,
                    'comments': doc.metrics.comments,
                },
                'content_info': {
                    'title': doc.content_info.title,
                    'type': doc.content_info.type,
                    'url': doc.content_info.url,
                },
                'timestamp': doc.timestamp,
                'updated_at': doc.updated_at,
            }
        except:
            return None

    @classmethod
    def initialize_index(cls):
        """Initialize the Elasticsearch index."""
        configure_elasticsearch()
        
        # Create the index if it doesn't exist
        if not cls._index.exists():
            cls.init()
            
        return True

