from django.urls import path
from . import views

urlpatterns = [
    # CORE endpoints (required) - Combined view handles POST, PUT, GET
    path('content/<uuid:content_id>/', views.content_metrics_view, name='content_metrics'),
    
    # PLUS endpoints (optional)
    path('campaign/<uuid:campaign_id>/', views.get_campaign_metrics, name='get_campaign_metrics'),
    path('creator/<int:creator_id>/', views.get_creator_metrics, name='get_creator_metrics'),
]
