"""
Data models for MCP Citation Server.

This module contains Pydantic models for request/response validation
and data structures used throughout the citation system.
"""

from .requests import (
    CitationSearchRequest,
    AdvancedSearchRequest,
    CitationFormatRequest,
    BibliographyRequest
)

from .responses import (
    CitationResult,
    AuthorInfo
)

__all__ = [
    # Request models
    "CitationSearchRequest",
    "AdvancedSearchRequest", 
    "CitationFormatRequest",
    "BibliographyRequest",
    
    # Response models
    "CitationResult",
    "AuthorInfo"
]
