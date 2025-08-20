"""
MCP tool implementations for citation operations.

This module contains all the MCP tool implementations that provide
citation search, formatting, and management capabilities.
"""

from .search_tools import (
    search_google_scholar,
    advanced_scholar_search,
    search_pubmed,
    search_scopus,
    advanced_scopus_search_tool,
    scopus_paginated_search_tool,
    search_multiple_sources
)

from .citation_tools import (
    get_author_profile,
    format_citation_style,
    create_citation_bibliography
)

__all__ = [
    # Search tools
    "search_google_scholar",
    "advanced_scholar_search", 
    "search_pubmed",
    "search_scopus",
    "advanced_scopus_search_tool",
    "scopus_paginated_search_tool",
    "search_multiple_sources",
    
    # Citation tools
    "get_author_profile",
    "format_citation_style",
    "create_citation_bibliography"
]
