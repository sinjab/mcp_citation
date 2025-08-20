"""
MCP Citation Server - FastMCP implementation.

This module provides the main MCP server with citation tools,
resources, and prompts using the FastMCP architecture.
"""

import asyncio
from typing import Any, List, Dict, Optional
import logging

from mcp.server.fastmcp import FastMCP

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
    search_scopus,
    advanced_scopus_search_tool as advanced_scopus_search_func,
    scopus_paginated_search_tool as scopus_paginated_search_func,
    get_author_profile,
    format_citation_style,
    create_citation_bibliography,
    search_multiple_sources
)
from .resources import list_citation_sources, get_citation_help

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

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
    try:
        logger.info(f"Searching Google Scholar for: {query}")
        result = await search_google_scholar(query, num_results, None)
        logger.info(f"Found {len(result) if isinstance(result, list) else 0} results")
        return result
    except Exception as e:
        logger.error(f"Error in Google Scholar search: {e}")
        return [{"error": f"Error searching Google Scholar: {str(e)}"}]


@mcp.tool()
async def advanced_scholar_search_tool(
    query: str,
    author: Optional[str] = None,
    year_range: Optional[str] = None,
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """Search Google Scholar with advanced filters (author, year range)"""
    try:
        logger.info(f"Advanced Scholar search for: {query}, author: {author}, year_range: {year_range}")
        
        # Parse year_range if provided
        parsed_year_range = None
        if year_range and isinstance(year_range, str):
            try:
                # Expected format: "2020,2023" or "2020-2023"
                if ',' in year_range:
                    years = year_range.split(',')
                elif '-' in year_range:
                    years = year_range.split('-')
                else:
                    years = [year_range, year_range]
                
                if len(years) >= 2:
                    parsed_year_range = (int(years[0].strip()), int(years[1].strip()))
            except ValueError:
                logger.warning(f"Could not parse year range: {year_range}")
        
        result = await advanced_scholar_search(query, author, parsed_year_range, num_results, None)
        logger.info(f"Found {len(result) if isinstance(result, list) else 0} results")
        return result
    except Exception as e:
        logger.error(f"Error in advanced Scholar search: {e}")
        return [{"error": f"Error in advanced Scholar search: {str(e)}"}]


@mcp.tool()
async def search_pubmed_tool(
    query: str,
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """Search PubMed for biomedical and scientific literature"""
    try:
        logger.info(f"Searching PubMed for: {query}")
        result = await search_pubmed(query, num_results, None)
        
        # Handle the case where PubMed returns a single dict instead of a list
        if isinstance(result, dict) and not isinstance(result, list):
            result = [result]
        elif not isinstance(result, list):
            result = []
        
        logger.info(f"Found {len(result)} results")
        return result
    except Exception as e:
        logger.error(f"Error in PubMed search: {e}")
        return [{"error": f"Error searching PubMed: {str(e)}"}]


@mcp.tool()
async def get_author_profile_tool(author_name: str) -> Dict[str, Any]:
    """Get detailed information about an author from Google Scholar"""
    try:
        logger.info(f"Getting author profile for: {author_name}")
        result = await get_author_profile(author_name, None)
        return result
    except Exception as e:
        logger.error(f"Error getting author profile: {e}")
        return {"error": f"Error getting author profile: {str(e)}"}


@mcp.tool()
async def format_citation_style_tool(
    article_data: str, 
    style: str = "apa"
) -> str:
    """Format article data into a citation string using specified style"""
    try:
        logger.info(f"Formatting citation in {style} style")
        
        # Try to parse article_data if it's a string
        import json
        if isinstance(article_data, str):
            try:
                article_dict = json.loads(article_data)
            except json.JSONDecodeError:
                # If not valid JSON, treat as-is
                article_dict = {"title": article_data}
        else:
            article_dict = article_data
            
        result = await format_citation_style(article_dict, style, None)
        return result
    except Exception as e:
        logger.error(f"Error formatting citation: {e}")
        return f"Error formatting citation: {str(e)}"


@mcp.tool()
async def create_citation_bibliography_tool(
    articles: str, 
    style: str = "apa"
) -> str:
    """Create a bibliography from a list of articles in specified style"""
    try:
        logger.info(f"Creating bibliography in {style} style")
        
        # Try to parse articles if it's a string
        import json
        if isinstance(articles, str):
            try:
                articles_list = json.loads(articles)
            except json.JSONDecodeError:
                # If not valid JSON, create a simple list
                articles_list = [{"title": articles}]
        else:
            articles_list = articles
            
        result = await create_citation_bibliography(articles_list, style, None)
        
        # Return the properly formatted bibliography
        return result
    except Exception as e:
        logger.error(f"Error creating bibliography: {e}")
        return f"Error creating bibliography: {str(e)}"


@mcp.tool()
async def search_multiple_sources_tool(
    query: str,
    sources: Optional[str] = None,
    num_results: int = 5
) -> Dict[str, List[Dict[str, Any]]]:
    """Search multiple academic sources simultaneously"""
    try:
        logger.info(f"Searching multiple sources for: {query}")
        
        # Parse sources if provided
        sources_list = None
        if sources and isinstance(sources, str):
            try:
                import json
                sources_list = json.loads(sources)
            except ValueError:
                # Split by comma if not JSON
                sources_list = [s.strip() for s in sources.split(',')]
        
        result = await search_multiple_sources(query, sources_list, num_results, None)
        logger.info(f"Search completed across sources")
        return result
    except Exception as e:
        logger.error(f"Error in multi-source search: {e}")
        return {"error": [f"Error in multi-source search: {str(e)}"]}


@mcp.tool()
async def search_scopus_tool(
    query: str,
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """Search Scopus for academic articles using keywords"""
    try:
        logger.info(f"Searching Scopus for: {query}")
        result = await search_scopus(query, num_results, None)
        logger.info(f"Found {len(result) if isinstance(result, list) else 0} results")
        return result
    except Exception as e:
        logger.error(f"Error in Scopus search: {e}")
        return [{"error": f"Error searching Scopus: {str(e)}"}]


@mcp.tool()
async def advanced_scopus_search_tool(
    query: str,
    author: Optional[str] = None,
    year_range: Optional[str] = None,
    journal: Optional[str] = None,
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """Search Scopus with advanced filters (author, year range, journal)"""
    try:
        logger.info(f"Advanced Scopus search for: {query}, author: {author}, year_range: {year_range}, journal: {journal}")
        
        # Parse year_range if provided
        parsed_year_range = None
        if year_range and isinstance(year_range, str):
            try:
                # Expected format: "2020,2023" or "2020-2023"
                if ',' in year_range:
                    years = year_range.split(',')
                elif '-' in year_range:
                    years = year_range.split('-')
                else:
                    years = [year_range, year_range]
                
                if len(years) >= 2:
                    parsed_year_range = (int(years[0].strip()), int(years[1].strip()))
            except ValueError:
                logger.warning(f"Could not parse year range: {year_range}")
        
        result = await advanced_scopus_search_func(query, author, parsed_year_range, journal, num_results, None)
        logger.info(f"Found {len(result) if isinstance(result, list) else 0} results")
        return result
    except Exception as e:
        logger.error(f"Error in advanced Scopus search: {e}")
        return [{"error": f"Error in advanced Scopus search: {str(e)}"}]


@mcp.tool()
async def scopus_paginated_search_tool(
    query: str,
    max_results: int = 50
) -> List[Dict[str, Any]]:
    """Perform a paginated Scopus search to retrieve comprehensive results"""
    try:
        logger.info(f"Starting paginated Scopus search for: {query}")
        result = await scopus_paginated_search_func(query, max_results, None)
        logger.info(f"Found {len(result) if isinstance(result, list) else 0} results")
        return result
    except Exception as e:
        logger.error(f"Error in paginated Scopus search: {e}")
        return [{"error": f"Error in paginated Scopus search: {str(e)}"}]


# =============================================================================
# Resources and Prompts
# =============================================================================

@mcp.resource("citation://sources")
def list_citation_sources_resource() -> str:
    """List available citation sources and their capabilities"""
    try:
        sources = list_citation_sources()
        import json
        return json.dumps(sources, indent=2)
    except Exception as e:
        logger.error(f"Error listing citation sources: {e}")
        return f"Error listing citation sources: {str(e)}"


@mcp.prompt("citation_help")
def get_citation_help_prompt() -> str:
    """Get interactive guidance for citation operations"""
    try:
        return get_citation_help()
    except Exception as e:
        logger.error(f"Error getting citation help: {e}")
        return f"Error getting citation help: {str(e)}"


# =============================================================================
# Server Configuration
# =============================================================================

def main():
    """Main entry point for MCP Citation Server"""
    logger.info("Starting MCP Citation Server")
    try:
        mcp.run()
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
