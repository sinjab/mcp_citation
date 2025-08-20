"""
Search-related MCP tools for citation operations.

This module contains MCP tool implementations for searching
academic sources and retrieving citation data.
"""

import asyncio
from typing import Any, List, Dict, Optional, Tuple

from mcp.server.fastmcp import Context

from ..config import MAX_SEARCH_RESULTS
from ..search import (
    google_scholar_search,
    advanced_google_scholar_search,
    pubmed_search,
    scopus_search,
    advanced_scopus_search,
    scopus_paginated_search
)


async def search_google_scholar(
    query: str, 
    num_results: int = 5,
    ctx: Context = None
) -> List[Dict[str, Any]]:
    """Search Google Scholar for academic articles using keywords"""
    try:
        # Validate input
        if not query or not query.strip():
            if ctx:
                await ctx.error("Empty or invalid search query")
            return [{"error": "Empty or invalid search query"}]
        
        if num_results < 1 or num_results > MAX_SEARCH_RESULTS:
            if ctx:
                await ctx.error(f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}")
            return [{"error": f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}"}]
        
        if ctx:
            await ctx.info(f"Searching Google Scholar for: {query}")
        
        results = await asyncio.to_thread(google_scholar_search, query, num_results)
        
        if not results:
            if ctx:
                await ctx.info("No results found")
            return []
        
        if ctx:
            await ctx.info(f"Found {len(results)} results from Google Scholar")
        return results
        
    except Exception as e:
        if ctx:
            await ctx.error(f"Google Scholar search failed: {str(e)}")
        return [{"error": f"Search failed: {str(e)}"}]


async def advanced_scholar_search(
    query: str,
    author: Optional[str] = None,
    year_range: Optional[Tuple[int, int]] = None,
    num_results: int = 5,
    ctx: Context = None
) -> List[Dict[str, Any]]:
    """Search Google Scholar with advanced filters (author, year range)"""
    try:
        # Validate input
        if not query or not query.strip():
            if ctx:
                await ctx.error("Empty or invalid search query")
            return [{"error": "Empty or invalid search query"}]
        
        if num_results < 1 or num_results > MAX_SEARCH_RESULTS:
            if ctx:
                await ctx.error(f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}")
            return [{"error": f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}"}]
        
        # Validate year range if provided
        if year_range:
            if not isinstance(year_range, Tuple) or len(year_range) != 2:
                if ctx:
                    await ctx.error("Invalid year range format. Expected tuple (start_year, end_year)")
                return [{"error": "Invalid year range format. Expected tuple (start_year, end_year)"}]
            start_year, end_year = year_range
            if not (isinstance(start_year, int) and isinstance(end_year, int) and start_year <= end_year):
                if ctx:
                    await ctx.error("Invalid year range values")
                return [{"error": "Invalid year range values"}]
        
        if ctx:
            await ctx.info(f"Advanced search: {query}, author: {author}, years: {year_range}")
        
        results = await asyncio.to_thread(
            advanced_google_scholar_search,
            query, author, year_range, num_results
        )
        
        if not results:
            if ctx:
                await ctx.info("No results found")
            return []
        
        if ctx:
            await ctx.info(f"Found {len(results)} results from advanced search")
        return results
        
    except Exception as e:
        if ctx:
            await ctx.error(f"Advanced search failed: {str(e)}")
        return [{"error": f"Advanced search failed: {str(e)}"}]


async def search_pubmed(
    query: str,
    num_results: int = 5,
    ctx: Context = None
) -> List[Dict[str, Any]]:
    """Search PubMed for biomedical and scientific literature"""
    try:
        # Validate input
        if not query or not query.strip():
            if ctx:
                await ctx.error("Empty or invalid search query")
            return [{"error": "Empty or invalid search query"}]
        
        if num_results < 1 or num_results > MAX_SEARCH_RESULTS:
            if ctx:
                await ctx.error(f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}")
            return [{"error": f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}"}]
        
        if ctx:
            await ctx.info(f"Searching PubMed for: {query}")
        
        results = await asyncio.to_thread(pubmed_search, query, num_results)
        
        if not results:
            if ctx:
                await ctx.info("No results found")
            return []
        
        if ctx:
            await ctx.info(f"Found {len(results)} results from PubMed")
        return results
        
    except Exception as e:
        if ctx:
            await ctx.error(f"PubMed search failed: {str(e)}")
        return [{"error": f"PubMed search failed: {str(e)}"}]


async def search_scopus(
    query: str,
    num_results: int = 5,
    ctx: Context = None
) -> List[Dict[str, Any]]:
    """Search Scopus for academic articles using keywords"""
    try:
        # Validate input
        if not query or not query.strip():
            if ctx:
                await ctx.error("Empty or invalid search query")
            return [{"error": "Empty or invalid search query"}]
        
        if num_results < 1 or num_results > MAX_SEARCH_RESULTS:
            if ctx:
                await ctx.error(f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}")
            return [{"error": f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}"}]
        
        if ctx:
            await ctx.info(f"Searching Scopus for: {query}")
        
        results = await asyncio.to_thread(scopus_search, query, num_results)
        
        if not results:
            if ctx:
                await ctx.info("No results found")
            return []
        
        if ctx:
            await ctx.info(f"Found {len(results)} results from Scopus")
        return results
        
    except Exception as e:
        if ctx:
            await ctx.error(f"Scopus search failed: {str(e)}")
        return [{"error": f"Search failed: {str(e)}"}]


async def advanced_scopus_search_tool(
    query: str,
    author: Optional[str] = None,
    year_range: Optional[Tuple[int, int]] = None,
    journal: Optional[str] = None,
    num_results: int = 5,
    ctx: Context = None
) -> List[Dict[str, Any]]:
    """Search Scopus with advanced filters (author, year range, journal)"""
    try:
        # Validate input
        if not query or not query.strip():
            if ctx:
                await ctx.error("Empty or invalid search query")
            return [{"error": "Empty or invalid search query"}]
        
        if num_results < 1 or num_results > MAX_SEARCH_RESULTS:
            if ctx:
                await ctx.error(f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}")
            return [{"error": f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}"}]
        
        # Validate year range if provided
        if year_range:
            if not isinstance(year_range, Tuple) or len(year_range) != 2:
                if ctx:
                    await ctx.error("Invalid year range format. Expected tuple (start_year, end_year)")
                return [{"error": "Invalid year range format. Expected tuple (start_year, end_year)"}]
            start_year, end_year = year_range
            if not (isinstance(start_year, int) and isinstance(end_year, int) and start_year <= end_year):
                if ctx:
                    await ctx.error("Invalid year range values")
                return [{"error": "Invalid year range values"}]
        
        if ctx:
            await ctx.info(f"Advanced Scopus search: {query}, author: {author}, years: {year_range}, journal: {journal}")
        
        results = await asyncio.to_thread(
            advanced_scopus_search,
            query, author, year_range, journal, num_results
        )
        
        if not results:
            if ctx:
                await ctx.info("No results found")
            return []
        
        if ctx:
            await ctx.info(f"Found {len(results)} results from advanced Scopus search")
        return results
        
    except Exception as e:
        if ctx:
            await ctx.error(f"Advanced Scopus search failed: {str(e)}")
        return [{"error": f"Advanced Scopus search failed: {str(e)}"}]


async def scopus_paginated_search_tool(
    query: str,
    max_results: int = 50,
    ctx: Context = None
) -> List[Dict[str, Any]]:
    """Perform a paginated Scopus search to retrieve comprehensive results"""
    try:
        # Validate input
        if not query or not query.strip():
            if ctx:
                await ctx.error("Empty or invalid search query")
            return [{"error": "Empty or invalid search query"}]
        
        max_results = min(max(max_results, 1), 100)  # Limit to 100 for paginated search
        
        if ctx:
            await ctx.info(f"Starting paginated Scopus search for: {query}")
        
        results = await asyncio.to_thread(scopus_paginated_search, query, max_results)
        
        if not results:
            if ctx:
                await ctx.info("No results found")
            return []
        
        if ctx:
            await ctx.info(f"Found {len(results)} results from paginated Scopus search")
        return results
        
    except Exception as e:
        if ctx:
            await ctx.error(f"Paginated Scopus search failed: {str(e)}")
        return [{"error": f"Paginated search failed: {str(e)}"}]


async def search_multiple_sources(
    query: str,
    sources: List[str] = None,
    num_results: int = 5,
    ctx: Context = None
) -> Dict[str, List[Dict[str, Any]]]:
    """Search multiple academic sources simultaneously"""
    try:
        # Validate input
        if not query or not query.strip():
            if ctx:
                await ctx.error("Empty or invalid search query")
            return {"error": "Empty or invalid search query"}
        
        if num_results < 1 or num_results > MAX_SEARCH_RESULTS:
            if ctx:
                await ctx.error(f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}")
            return {"error": f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}"}
        
        # Default sources if none specified
        if not sources:
            sources = ['google_scholar', 'pubmed', 'scopus']
        
        # Validate sources
        allowed_sources = ['google_scholar', 'pubmed', 'scopus']
        for source in sources:
            if source not in allowed_sources:
                if ctx:
                    await ctx.error(f"Unsupported source: {source}")
                return {"error": f"Unsupported source: {source}"}
        
        if ctx:
            await ctx.info(f"Searching multiple sources for: {query}")
        
        results = {}
        
        # Search each source
        for source in sources:
            try:
                if source == 'google_scholar':
                    source_results = await asyncio.to_thread(google_scholar_search, query, num_results)
                elif source == 'pubmed':
                    source_results = await asyncio.to_thread(pubmed_search, query, num_results)
                elif source == 'scopus':
                    source_results = await asyncio.to_thread(scopus_search, query, num_results)
                else:
                    continue
                
                results[source] = source_results
                if ctx:
                    await ctx.info(f"Found {len(source_results)} results from {source}")
                
            except Exception as e:
                if ctx:
                    await ctx.error(f"Search failed for {source}: {str(e)}")
                results[source] = [{"error": f"Search failed: {str(e)}"}]
        
        return results
        
    except Exception as e:
        if ctx:
            await ctx.error(f"Multi-source search failed: {str(e)}")
        return {"error": f"Multi-source search failed: {str(e)}"}
