"""
MCP resources and prompts for citation operations.

This module contains MCP resource definitions and prompt content
that provide information and guidance for citation operations.
"""

from .sources import list_citation_sources
from .help import get_citation_help

__all__ = [
    "list_citation_sources",
    "get_citation_help"
]
