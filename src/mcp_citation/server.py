"""
MCP Citation Server - FastMCP implementation.

This module provides the main MCP server with citation tools,
resources, and prompts using the modular architecture.
"""

import asyncio
from typing import Any, List, Dict, Optional

from mcp.server.fastmcp import Context, FastMCP

from .models import (
    CitationSearchRequest,
    AdvancedSearchRequest,
    CitationFormatRequest,
    BibliographyRequest
)
from .tools import (
    search_google_scholar,
    advanced_scholar_search,
    search_pubmed,
    get_author_profile,
    format_citation_style,
    create_citation_bibliography,
    search_multiple_sources
)
from .resources import list_citation_sources, get_citation_help

# Create MCP server
mcp = FastMCP("MCP Citation Server")

# =============================================================================
# Citation Tools
# =============================================================================

@mcp.tool()
async def search_google_scholar_tool(
    query: str, 
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """Search Google Scholar for academic articles using keywords"""
    return await search_google_scholar(query, num_results, None)


@mcp.tool()
async def advanced_scholar_search_tool(
    query: str,
    author: Optional[str] = None,
    year_range: Optional[tuple] = None,
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """Search Google Scholar with advanced filters (author, year range)"""
    return await advanced_scholar_search(query, author, year_range, num_results, None)


@mcp.tool()
async def search_pubmed_tool(
    query: str,
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """Search PubMed for biomedical and scientific literature"""
    return await search_pubmed(query, num_results, None)


@mcp.tool()
async def get_author_profile_tool(author_name: str) -> Dict[str, Any]:
    """Get detailed information about an author from Google Scholar"""
    return await get_author_profile(author_name, None)


@mcp.tool()
async def format_citation_style_tool(
    article_data: Dict[str, Any], 
    style: str = "apa"
) -> str:
    """Format article data into a citation string using specified style"""
    return await format_citation_style(article_data, style, None)


@mcp.tool()
async def create_citation_bibliography_tool(
    articles: List[Dict[str, Any]], 
    style: str = "apa"
) -> List[str]:
    """Create a bibliography from a list of articles in specified style"""
    return await create_citation_bibliography(articles, style, None)


@mcp.tool()
async def search_multiple_sources_tool(
    query: str,
    sources: List[str] = None,
    num_results: int = 5
) -> Dict[str, List[Dict[str, Any]]]:
    """Search multiple academic sources simultaneously"""
    return await search_multiple_sources(query, sources, num_results, None)


# =============================================================================
# Resources and Prompts
# =============================================================================

@mcp.resource("citation://sources")
def list_citation_sources_resource() -> List[Dict[str, Any]]:
    """List available citation sources and their capabilities"""
    return list_citation_sources()


@mcp.prompt("citation_help")
def get_citation_help_prompt() -> str:
    """Get interactive guidance for citation operations"""
    return get_citation_help()


# =============================================================================
# Server Configuration
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(mcp.app, host="0.0.0.0", port=8000)
