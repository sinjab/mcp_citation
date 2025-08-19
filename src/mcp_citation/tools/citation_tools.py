"""
Citation-related MCP tools for formatting and bibliography creation.

This module contains MCP tool implementations for citation formatting,
bibliography generation, and author profile retrieval.
"""

import asyncio
from typing import Any, List, Dict

from mcp.server.fastmcp import Context

from ..search import get_author_info
from ..formatters import format_citation, create_bibliography


async def get_author_profile(
    author_name: str,
    ctx: Context = None
) -> Dict[str, Any]:
    """Get detailed information about an author from Google Scholar"""
    try:
        # Validate input
        if not author_name or not author_name.strip():
            if ctx:
                await ctx.error("Empty or invalid author name")
            return {"error": "Empty or invalid author name"}
        
        if ctx:
            await ctx.info(f"Retrieving author profile for: {author_name}")
        
        author_info = await asyncio.to_thread(get_author_info, author_name)
        
        if "error" in author_info:
            if ctx:
                await ctx.error(f"Failed to get author profile: {author_info['error']}")
            return author_info
        
        if ctx:
            await ctx.info(f"Retrieved profile for {author_name}")
        return author_info
        
    except Exception as e:
        if ctx:
            await ctx.error(f"Failed to get author profile: {str(e)}")
        return {"error": f"Failed to get author profile: {str(e)}"}


async def format_citation_style(
    article_data: Dict[str, Any], 
    style: str = "apa",
    ctx: Context = None
) -> str:
    """Format article data into a citation string using specified style"""
    try:
        # Validate input
        if not article_data:
            if ctx:
                await ctx.error("No article data provided")
            return "Error: No article data provided"
        
        if not isinstance(article_data, dict):
            if ctx:
                await ctx.error("Invalid article data format")
            return "Error: Invalid article data format"
        
        # Validate style
        allowed_styles = ['apa', 'mla', 'chicago']
        if style.lower() not in allowed_styles:
            if ctx:
                await ctx.error(f"Unsupported citation style: {style}")
            return f"Error: Unsupported citation style: {style}"
        
        if ctx:
            await ctx.info(f"Formatting citation in {style.upper()} style")
        
        citation = await asyncio.to_thread(format_citation, article_data, style)
        
        if citation.startswith("Error"):
            if ctx:
                await ctx.error(f"Citation formatting failed: {citation}")
            return citation
        
        if ctx:
            await ctx.info(f"Citation formatted successfully in {style.upper()} style")
        return citation
        
    except Exception as e:
        if ctx:
            await ctx.error(f"Citation formatting failed: {str(e)}")
        return f"Error formatting citation: {str(e)}"


async def create_citation_bibliography(
    articles: List[Dict[str, Any]], 
    style: str = "apa",
    ctx: Context = None
) -> List[str]:
    """Create a bibliography from a list of articles in specified style"""
    try:
        # Validate input
        if not articles:
            if ctx:
                await ctx.error("No articles provided")
            return ["Error: No articles provided"]
        
        if not isinstance(articles, list):
            if ctx:
                await ctx.error("Invalid articles format")
            return ["Error: Invalid articles format"]
        
        if len(articles) == 0:
            if ctx:
                await ctx.error("Empty articles list")
            return ["Error: No articles provided"]
        
        # Validate style
        allowed_styles = ['apa', 'mla', 'chicago']
        if style.lower() not in allowed_styles:
            if ctx:
                await ctx.error(f"Unsupported citation style: {style}")
            return [f"Error: Unsupported citation style: {style}"]
        
        if ctx:
            await ctx.info(f"Creating bibliography in {style.upper()} style for {len(articles)} articles")
        
        bibliography = await asyncio.to_thread(create_bibliography, articles, style)
        
        if bibliography and isinstance(bibliography, list) and bibliography[0].startswith("Error"):
            if ctx:
                await ctx.error(f"Bibliography creation failed: {bibliography[0]}")
            return bibliography
        
        # Return the bibliography as a list
        if isinstance(bibliography, list):
            result = bibliography
        else:
            result = [str(bibliography)]
        
        if ctx:
            await ctx.info(f"Bibliography created successfully with {len(result)} citations")
        return result
        
    except Exception as e:
        if ctx:
            await ctx.error(f"Bibliography creation failed: {str(e)}")
        return [f"Error creating bibliography: {str(e)}"]
