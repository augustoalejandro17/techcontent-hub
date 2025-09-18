"""
URL patterns for campaign management API.

Currently provides placeholder endpoints for future campaign functionality.
Campaign management is handled through Django admin interface.
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.campaigns_placeholder, name='campaigns_placeholder'),
]
