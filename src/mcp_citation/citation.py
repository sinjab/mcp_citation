"""
Citation management module for MCP Citation Server.

This module provides a unified interface for all citation functionality,
importing from the modular components.
"""

# Import all functionality from modular components
from .search import (
    google_scholar_search,
    advanced_google_scholar_search,
    pubmed_search,
    get_author_info
)

from .formatters import (
    format_citation,
    create_bibliography
)

# Export all functions for backward compatibility
__all__ = [
    # Search functions
    "google_scholar_search",
    "advanced_google_scholar_search", 
    "pubmed_search",
    "get_author_info",
    
    # Formatting functions
    "format_citation",
    "create_bibliography"
]
