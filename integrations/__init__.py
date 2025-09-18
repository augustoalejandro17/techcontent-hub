"""
Integrations package for TechContent Hub.

This package contains integrations with external services:
- Elasticsearch: Search and metrics storage
- Redis: Caching and session storage  
- Email: SMTP integration for notifications

Each integration is modular and can be configured independently.
"""

__version__ = "1.0.0"
__author__ = "TechContent Hub Team"

# Available integrations
__all__ = [
    'elasticsearch',
    'redis', 
    'email_integration',
]
