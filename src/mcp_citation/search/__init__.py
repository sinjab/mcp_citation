"""
Search functionality for MCP Citation Server.

This module contains search implementations for various academic sources
including Google Scholar and PubMed.
"""

from .google_scholar import google_scholar_search, advanced_google_scholar_search
from .pubmed import pubmed_search
from .author import get_author_info

__all__ = [
    "google_scholar_search",
    "advanced_google_scholar_search",
    "pubmed_search",
    "get_author_info"
]
