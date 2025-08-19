"""
MCP Citation Server - Academic citation management and research automation.

This package provides a Model Context Protocol server for academic citation
management, including search, formatting, and bibliography generation.
"""

# Core functionality - import only when needed
try:
    from .citation import (
        google_scholar_search,
        advanced_google_scholar_search,
        pubmed_search,
        get_author_info,
        format_citation,
        create_bibliography
    )
    CORE_AVAILABLE = True
except ImportError:
    CORE_AVAILABLE = False

# Models - always available
from .models import (
    CitationSearchRequest,
    AdvancedSearchRequest,
    CitationFormatRequest,
    BibliographyRequest,
    CitationResult,
    AuthorInfo
)

# Configuration - always available
from .config import (
    MAX_SEARCH_RESULTS,
    SEARCH_TIMEOUT,
    SUPPORTED_CITATION_STYLES,
    SUPPORTED_SEARCH_SOURCES
)

# Server - import only when needed
try:
    from .server import mcp
    SERVER_AVAILABLE = True
except ImportError:
    SERVER_AVAILABLE = False

__version__ = "1.0.0"
__author__ = "MCP Citation Team"

__all__ = [
    # Core functionality (conditional)
    "google_scholar_search",
    "advanced_google_scholar_search",
    "pubmed_search",
    "get_author_info",
    "format_citation",
    "create_bibliography",
    
    # Models (always available)
    "CitationSearchRequest",
    "AdvancedSearchRequest",
    "CitationFormatRequest",
    "BibliographyRequest",
    "CitationResult",
    "AuthorInfo",
    
    # Configuration (always available)
    "MAX_SEARCH_RESULTS",
    "SEARCH_TIMEOUT",
    "SUPPORTED_CITATION_STYLES",
    "SUPPORTED_SEARCH_SOURCES",
    
    # Server (conditional)
    "mcp",
    
    # Availability flags
    "CORE_AVAILABLE",
    "SERVER_AVAILABLE"
]
