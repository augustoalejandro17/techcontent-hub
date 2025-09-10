"""
Serializers for content metrics API.
"""

from rest_framework import serializers


class MetricsDataSerializer(serializers.Serializer):
    """Serializer for metrics data structure."""
    views = serializers.IntegerField(min_value=0, required=True)
    likes = serializers.IntegerField(min_value=0, required=True)
    shares = serializers.IntegerField(min_value=0, required=True)
    comments = serializers.IntegerField(min_value=0, required=True)


class ContentInfoSerializer(serializers.Serializer):
    """Serializer for content info structure."""
    title = serializers.CharField(max_length=200, required=True)
    type = serializers.CharField(max_length=50, required=True)
    url = serializers.URLField(required=True)


class ContentMetricsSerializer(serializers.Serializer):
    """Serializer for uploading/updating content metrics."""
    metrics = MetricsDataSerializer(required=True)
    
    def validate_metrics(self, value):
        """Validate metrics data."""
        required_fields = ['views', 'likes', 'shares', 'comments']
        for field in required_fields:
            if field not in value:
                raise serializers.ValidationError(f"'{field}' is required in metrics")
            if not isinstance(value[field], int) or value[field] < 0:
                raise serializers.ValidationError(f"'{field}' must be a non-negative integer")
        return value


class ContentMetricsResponseSerializer(serializers.Serializer):
    """Serializer for content metrics response."""
    content_id = serializers.UUIDField()
    campaign_id = serializers.UUIDField()
    creator_id = serializers.CharField()
    company_id = serializers.UUIDField()
    site_id = serializers.CharField()
    metrics = MetricsDataSerializer()
    content_info = ContentInfoSerializer()
    timestamp = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()


class CampaignMetricsSerializer(serializers.Serializer):
    """Serializer for aggregated campaign metrics."""
    campaign_id = serializers.UUIDField()
    campaign_name = serializers.CharField()
    company_name = serializers.CharField()
    total_views = serializers.IntegerField()
    total_likes = serializers.IntegerField()
    total_shares = serializers.IntegerField()
    total_comments = serializers.IntegerField()
    content_count = serializers.IntegerField()
    creator_count = serializers.IntegerField()


class CreatorMetricsSerializer(serializers.Serializer):
    """Serializer for aggregated creator metrics."""
    creator_id = serializers.CharField()
    creator_name = serializers.CharField()
    creator_username = serializers.CharField()
    total_views = serializers.IntegerField()
    total_likes = serializers.IntegerField()
    total_shares = serializers.IntegerField()
    total_comments = serializers.IntegerField()
    content_count = serializers.IntegerField()
    campaign_count = serializers.IntegerField()