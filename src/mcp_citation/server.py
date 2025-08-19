import asyncio
import os
import time
from datetime import datetime
from typing import Any, List, Dict, Optional

from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

from .citation import (
    google_scholar_search,
    advanced_google_scholar_search,
    get_author_info,
    format_citation,
    create_bibliography
)

# Citation server configuration
MAX_SEARCH_RESULTS = int(os.getenv("MCP_CITATION_MAX_SEARCH_RESULTS", "20"))  # Default max results
SEARCH_TIMEOUT = int(os.getenv("MCP_CITATION_SEARCH_TIMEOUT", "30"))  # Search timeout in seconds


class CitationSearchRequest(BaseModel):
    """Citation search request model"""
    query: str = Field(..., description="Search query", min_length=1, max_length=500)
    num_results: int = Field(default=5, description="Number of results to return", ge=1, le=50)
    source: str = Field(default="google_scholar", description="Search source")


class CitationResult(BaseModel):
    """Citation search result"""
    title: str = Field(..., description="Article title")
    authors: str = Field(..., description="Author names")
    abstract: str = Field(default="", description="Article abstract")
    url: str = Field(default="", description="Article URL")
    source: str = Field(..., description="Source of the result")
    year: Optional[str] = Field(default=None, description="Publication year")


class AuthorInfo(BaseModel):
    """Author information model"""
    name: str = Field(..., description="Author name")
    affiliation: str = Field(default="", description="Author affiliation")
    interests: List[str] = Field(default=[], description="Research interests")
    citedby: int = Field(default=0, description="Total citations")
    publications: List[Dict[str, Any]] = Field(default=[], description="Recent publications")


class CitationFormatRequest(BaseModel):
    """Citation formatting request"""
    article_data: Dict[str, Any] = Field(..., description="Article data to format")
    style: str = Field(default="apa", description="Citation style (apa, mla, chicago)")


class BibliographyRequest(BaseModel):
    """Bibliography creation request"""
    articles: List[Dict[str, Any]] = Field(..., description="List of articles")
    style: str = Field(default="apa", description="Citation style for bibliography")


# Create MCP server
mcp = FastMCP("MCP Citation Server")











# =============================================================================
# Citation Tools
# =============================================================================

@mcp.tool()
async def search_google_scholar(
    query: str, 
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """Search Google Scholar for academic articles using keywords"""
    await ctx.info(f"Searching Google Scholar for: {query}")
    
    try:
        results = await asyncio.to_thread(google_scholar_search, query, num_results)
        await ctx.info(f"Found {len(results)} results from Google Scholar")
        return results
    except Exception as e:
        await ctx.error(f"Google Scholar search failed: {str(e)}")
        return [{"error": f"Search failed: {str(e)}"}]


@mcp.tool()
async def advanced_scholar_search(
    query: str,
    author: Optional[str] = None,
    year_range: Optional[tuple] = None,
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """Search Google Scholar with advanced filters (author, year range)"""
    await ctx.info(f"Advanced search: {query}, author: {author}, years: {year_range}")
    
    try:
        results = await asyncio.to_thread(
            advanced_google_scholar_search,
            query, author, year_range, num_results
        )
        await ctx.info(f"Found {len(results)} results from advanced search")
        return results
    except Exception as e:
        await ctx.error(f"Advanced search failed: {str(e)}")
        return [{"error": f"Advanced search failed: {str(e)}"}]


@mcp.tool()
async def get_author_profile(author_name: str) -> Dict[str, Any]:
    """Get detailed information about an author from Google Scholar"""
    await ctx.info(f"Retrieving author profile for: {author_name}")
    
    try:
        author_info = await asyncio.to_thread(get_author_info, author_name)
        await ctx.info(f"Retrieved profile for {author_name}")
        return author_info
    except Exception as e:
        await ctx.error(f"Failed to get author profile: {str(e)}")
        return {"error": f"Failed to get author profile: {str(e)}"}


@mcp.tool()
async def format_citation_style(
    article_data: Dict[str, Any], 
    style: str = "apa"
) -> str:
    """Format article data into a citation string using specified style"""
    await ctx.info(f"Formatting citation in {style.upper()} style")
    
    try:
        citation = await asyncio.to_thread(format_citation, article_data, style)
        await ctx.info(f"Citation formatted successfully in {style.upper()} style")
        return citation
    except Exception as e:
        await ctx.error(f"Citation formatting failed: {str(e)}")
        return f"Error formatting citation: {str(e)}"


@mcp.tool()
async def create_citation_bibliography(
    articles: List[Dict[str, Any]], 
    style: str = "apa"
) -> List[str]:
    """Create a bibliography from a list of articles in specified style"""
    await ctx.info(f"Creating bibliography in {style.upper()} style for {len(articles)} articles")
    
    try:
        bibliography = await asyncio.to_thread(create_bibliography, articles, style)
        await ctx.info(f"Bibliography created successfully with {len(bibliography)} citations")
        return bibliography
    except Exception as e:
        await ctx.error(f"Bibliography creation failed: {str(e)}")
        return [f"Error creating bibliography: {str(e)}"]





@mcp.resource("citation://sources")
def list_citation_sources() -> List[Dict[str, Any]]:
    """List available citation sources and their capabilities"""
    return [
        {
            "name": "Google Scholar",
            "type": "academic_search",
            "capabilities": [
                "keyword_search",
                "advanced_search",
                "author_search",
                "citation_formatting"
            ],
            "description": "Academic search engine for scholarly articles, theses, books, and court opinions"
        },
        {
            "name": "PubMed",
            "type": "medical_research",
            "capabilities": [
                "biomedical_search",
                "clinical_studies",
                "medical_literature"
            ],
            "description": "Database of biomedical literature and life sciences journals"
        }
    ]


@mcp.prompt()
def citation_help() -> str:
    """Get help about using the citation tools"""
    return """I can help you with academic citation and research operations:

1. Search for academic articles:
   - Use 'search_google_scholar' for basic keyword searches
   - Use 'advanced_scholar_search' with author and year filters
   - Example: search_google_scholar(query="machine learning", num_results=10)

2. Get author information:
   - Use 'get_author_profile' to retrieve detailed author profiles
   - Includes publications, citations, and research interests
   - Example: get_author_profile(author_name="Ian Goodfellow")

3. Format citations:
   - Use 'format_citation_style' to format articles in various styles
   - Supports APA, MLA, Chicago, and other formats
   - Example: format_citation_style(article_data=result, style="apa")

4. Create bibliographies:
   - Use 'create_citation_bibliography' to generate formatted bibliographies
   - Batch process multiple articles in consistent style
   - Example: create_citation_bibliography(articles=search_results, style="mla")

Available Citation Sources:
- Google Scholar: Academic articles, theses, books, and court opinions
- PubMed: Biomedical literature and life sciences journals (coming soon)

Citation Styles Supported:
- APA (American Psychological Association)
- MLA (Modern Language Association)
- Chicago
- Custom formats

Environment Configuration:
- MCP_CITATION_MAX_SEARCH_RESULTS: Maximum search results (default: 20)
- MCP_CITATION_SEARCH_TIMEOUT: Search timeout in seconds (default: 30)

Features:
- Academic search across multiple sources
- Advanced filtering by author, year, and keywords
- Automatic citation formatting
- Bibliography generation
- Research profile analysis
"""





def main() -> None:
    """Main entry point for the MCP server"""
    import sys
    from typing import Literal

    # Support transport selection via command line
    transport: Literal["stdio", "sse", "streamable-http"] = "stdio"  # default
    if len(sys.argv) > 1 and sys.argv[1] in ["stdio", "sse", "streamable-http"]:
        transport = sys.argv[1]  # type: ignore[assignment]

    mcp.run(transport=transport)


if __name__ == "__main__":
    main()
