"""
MCP Citation - A Model Context Protocol server for academic citation management
"""

from .server import mcp
from .citation import (
    google_scholar_search,
    advanced_google_scholar_search,
    pubmed_search,
    get_author_info,
    format_citation,
    create_bibliography
)

__version__ = "0.1.0"
__all__ = [
    "mcp",
    "google_scholar_search",
    "advanced_google_scholar_search", 
    "pubmed_search",
    "get_author_info",
    "format_citation",
    "create_bibliography"
]
