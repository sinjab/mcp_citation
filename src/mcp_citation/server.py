import asyncio
import os
import time
from datetime import datetime
from typing import Any, List, Dict, Optional

from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field, validator

from .citation import (
    google_scholar_search,
    advanced_google_scholar_search,
    get_author_info,
    format_citation,
    create_bibliography,
    pubmed_search
)

# Citation server configuration
MAX_SEARCH_RESULTS = int(os.getenv("MCP_CITATION_MAX_SEARCH_RESULTS", "20"))  # Default max results
SEARCH_TIMEOUT = int(os.getenv("MCP_CITATION_SEARCH_TIMEOUT", "30"))  # Search timeout in seconds


class CitationSearchRequest(BaseModel):
    """Citation search request model"""
    query: str = Field(..., description="Search query", min_length=1, max_length=500)
    num_results: int = Field(default=5, description="Number of results to return", ge=1, le=50)
    source: str = Field(default="google_scholar", description="Search source")
    
    @validator('source')
    def validate_source(cls, v):
        allowed_sources = ['google_scholar', 'pubmed', 'all']
        if v not in allowed_sources:
            raise ValueError(f'Source must be one of: {allowed_sources}')
        return v


class CitationResult(BaseModel):
    """Citation search result"""
    title: str = Field(..., description="Article title")
    authors: str = Field(..., description="Author names")
    abstract: str = Field(default="", description="Article abstract")
    url: str = Field(default="", description="Article URL")
    source: str = Field(..., description="Source of the result")
    year: Optional[str] = Field(default=None, description="Publication year")
    pmid: Optional[str] = Field(default=None, description="PubMed ID (for PubMed results)")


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
    
    @validator('style')
    def validate_style(cls, v):
        allowed_styles = ['apa', 'mla', 'chicago']
        if v.lower() not in allowed_styles:
            raise ValueError(f'Style must be one of: {allowed_styles}')
        return v.lower()


class BibliographyRequest(BaseModel):
    """Bibliography creation request"""
    articles: List[Dict[str, Any]] = Field(..., description="List of articles")
    style: str = Field(default="apa", description="Citation style for bibliography")
    
    @validator('style')
    def validate_style(cls, v):
        allowed_styles = ['apa', 'mla', 'chicago']
        if v.lower() not in allowed_styles:
            raise ValueError(f'Style must be one of: {allowed_styles}')
        return v.lower()


class AdvancedSearchRequest(BaseModel):
    """Advanced search request with filters"""
    query: str = Field(..., description="Search query", min_length=1, max_length=500)
    author: Optional[str] = Field(default=None, description="Author name filter")
    year_range: Optional[tuple] = Field(default=None, description="Year range filter (start, end)")
    num_results: int = Field(default=5, description="Number of results", ge=1, le=50)
    
    @validator('year_range')
    def validate_year_range(cls, v):
        if v is not None:
            if not isinstance(v, tuple) or len(v) != 2:
                raise ValueError('Year range must be a tuple with 2 elements')
            start, end = v
            if not (isinstance(start, int) and isinstance(end, int) and 1800 <= start <= end <= 2030):
                raise ValueError('Invalid year range. Must be between 1800-2030')
        return v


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
    try:
        # Validate input
        if not query or not query.strip():
            await ctx.error("Empty or invalid search query")
            return [{"error": "Empty or invalid search query"}]
        
        if num_results < 1 or num_results > MAX_SEARCH_RESULTS:
            await ctx.error(f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}")
            return [{"error": f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}"}]
        
        await ctx.info(f"Searching Google Scholar for: {query}")
        
        results = await asyncio.to_thread(google_scholar_search, query, num_results)
        
        if not results:
            await ctx.info("No results found")
            return []
        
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
    try:
        # Validate input
        if not query or not query.strip():
            await ctx.error("Empty or invalid search query")
            return [{"error": "Empty or invalid search query"}]
        
        if num_results < 1 or num_results > MAX_SEARCH_RESULTS:
            await ctx.error(f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}")
            return [{"error": f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}"}]
        
        # Validate year range if provided
        if year_range:
            if not isinstance(year_range, tuple) or len(year_range) != 2:
                await ctx.error("Invalid year range format. Expected tuple (start_year, end_year)")
                return [{"error": "Invalid year range format. Expected tuple (start_year, end_year)"}]
            start_year, end_year = year_range
            if not (isinstance(start_year, int) and isinstance(end_year, int) and start_year <= end_year):
                await ctx.error("Invalid year range values")
                return [{"error": "Invalid year range values"}]
        
        await ctx.info(f"Advanced search: {query}, author: {author}, years: {year_range}")
        
        results = await asyncio.to_thread(
            advanced_google_scholar_search,
            query, author, year_range, num_results
        )
        
        if not results:
            await ctx.info("No results found")
            return []
        
        await ctx.info(f"Found {len(results)} results from advanced search")
        return results
        
    except Exception as e:
        await ctx.error(f"Advanced search failed: {str(e)}")
        return [{"error": f"Advanced search failed: {str(e)}"}]


@mcp.tool()
async def search_pubmed(
    query: str,
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """Search PubMed for biomedical and scientific literature"""
    try:
        # Validate input
        if not query or not query.strip():
            await ctx.error("Empty or invalid search query")
            return [{"error": "Empty or invalid search query"}]
        
        if num_results < 1 or num_results > MAX_SEARCH_RESULTS:
            await ctx.error(f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}")
            return [{"error": f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}"}]
        
        await ctx.info(f"Searching PubMed for: {query}")
        
        results = await asyncio.to_thread(pubmed_search, query, num_results)
        
        if not results:
            await ctx.info("No results found")
            return []
        
        await ctx.info(f"Found {len(results)} results from PubMed")
        return results
        
    except Exception as e:
        await ctx.error(f"PubMed search failed: {str(e)}")
        return [{"error": f"PubMed search failed: {str(e)}"}]


@mcp.tool()
async def get_author_profile(author_name: str) -> Dict[str, Any]:
    """Get detailed information about an author from Google Scholar"""
    try:
        # Validate input
        if not author_name or not author_name.strip():
            await ctx.error("Empty or invalid author name")
            return {"error": "Empty or invalid author name"}
        
        await ctx.info(f"Retrieving author profile for: {author_name}")
        
        author_info = await asyncio.to_thread(get_author_info, author_name)
        
        if "error" in author_info:
            await ctx.error(f"Failed to get author profile: {author_info['error']}")
            return author_info
        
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
    try:
        # Validate input
        if not article_data:
            await ctx.error("No article data provided")
            return "Error: No article data provided"
        
        if not isinstance(article_data, dict):
            await ctx.error("Invalid article data format")
            return "Error: Invalid article data format"
        
        # Validate style
        allowed_styles = ['apa', 'mla', 'chicago']
        if style.lower() not in allowed_styles:
            await ctx.error(f"Unsupported citation style: {style}")
            return f"Error: Unsupported citation style: {style}"
        
        await ctx.info(f"Formatting citation in {style.upper()} style")
        
        citation = await asyncio.to_thread(format_citation, article_data, style)
        
        if citation.startswith("Error"):
            await ctx.error(f"Citation formatting failed: {citation}")
            return citation
        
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
    try:
        # Validate input
        if not articles:
            await ctx.error("No articles provided")
            return ["Error: No articles provided"]
        
        if not isinstance(articles, list):
            await ctx.error("Invalid articles format")
            return ["Error: Invalid articles format"]
        
        if len(articles) == 0:
            await ctx.error("Empty articles list")
            return ["Error: Empty articles list"]
        
        # Validate style
        allowed_styles = ['apa', 'mla', 'chicago']
        if style.lower() not in allowed_styles:
            await ctx.error(f"Unsupported citation style: {style}")
            return [f"Error: Unsupported citation style: {style}"]
        
        await ctx.info(f"Creating bibliography in {style.upper()} style for {len(articles)} articles")
        
        bibliography = await asyncio.to_thread(create_bibliography, articles, style)
        
        if bibliography and bibliography[0].startswith("Error"):
            await ctx.error(f"Bibliography creation failed: {bibliography[0]}")
            return bibliography
        
        await ctx.info(f"Bibliography created successfully with {len(bibliography)} citations")
        return bibliography
        
    except Exception as e:
        await ctx.error(f"Bibliography creation failed: {str(e)}")
        return [f"Error creating bibliography: {str(e)}"]


@mcp.tool()
async def search_multiple_sources(
    query: str,
    sources: List[str] = None,
    num_results: int = 5
) -> Dict[str, List[Dict[str, Any]]]:
    """Search multiple academic sources simultaneously"""
    try:
        # Validate input
        if not query or not query.strip():
            await ctx.error("Empty or invalid search query")
            return {"error": "Empty or invalid search query"}
        
        if num_results < 1 or num_results > MAX_SEARCH_RESULTS:
            await ctx.error(f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}")
            return {"error": f"Invalid number of results. Must be between 1 and {MAX_SEARCH_RESULTS}"}
        
        # Default sources if none specified
        if not sources:
            sources = ['google_scholar', 'pubmed']
        
        # Validate sources
        allowed_sources = ['google_scholar', 'pubmed']
        for source in sources:
            if source not in allowed_sources:
                await ctx.error(f"Unsupported source: {source}")
                return {"error": f"Unsupported source: {source}"}
        
        await ctx.info(f"Searching multiple sources for: {query}")
        
        results = {}
        
        # Search each source
        for source in sources:
            try:
                if source == 'google_scholar':
                    source_results = await asyncio.to_thread(google_scholar_search, query, num_results)
                elif source == 'pubmed':
                    source_results = await asyncio.to_thread(pubmed_search, query, num_results)
                else:
                    continue
                
                results[source] = source_results
                await ctx.info(f"Found {len(source_results)} results from {source}")
                
            except Exception as e:
                await ctx.error(f"Search failed for {source}: {str(e)}")
                results[source] = [{"error": f"Search failed: {str(e)}"}]
        
        return results
        
    except Exception as e:
        await ctx.error(f"Multi-source search failed: {str(e)}")
        return {"error": f"Multi-source search failed: {str(e)}"}


# =============================================================================
# Resources and Prompts
# =============================================================================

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
            "description": "Comprehensive academic search engine for articles, theses, books, and court opinions"
        },
        {
            "name": "PubMed",
            "type": "biomedical_search",
            "capabilities": [
                "biomedical_literature",
                "medical_research",
                "scientific_articles",
                "clinical_studies"
            ],
            "description": "National Library of Medicine's database of biomedical literature"
        }
    ]


@mcp.prompt("citation_help")
def get_citation_help() -> str:
    """Get interactive guidance for citation operations"""
    return """
# MCP Citation Server Help

## Available Tools

### Search Tools
- **search_google_scholar**: Basic Google Scholar search
- **advanced_scholar_search**: Advanced search with author/year filters
- **search_pubmed**: PubMed biomedical literature search
- **search_multiple_sources**: Search multiple sources simultaneously

### Citation Management
- **get_author_profile**: Get detailed author information
- **format_citation_style**: Format citations in APA, MLA, or Chicago style
- **create_citation_bibliography**: Generate formatted bibliographies

## Usage Examples

### Basic Search
```python
# Search for machine learning papers
results = await search_google_scholar("machine learning", 10)
```

### Advanced Search
```python
# Search for papers by specific author in year range
results = await advanced_scholar_search(
    "deep learning", 
    author="Geoffrey Hinton", 
    year_range=(2010, 2020), 
    num_results=15
)
```

### PubMed Search
```python
# Search for cancer research
results = await search_pubmed("cancer immunotherapy", 20)
```

### Citation Formatting
```python
# Format in APA style
citation = await format_citation_style(article_data, "apa")
```

## Citation Styles Supported
- **APA**: American Psychological Association
- **MLA**: Modern Language Association
- **Chicago**: Chicago Manual of Style

## Tips
- Use specific keywords for better results
- PubMed is specialized for biomedical research
- Google Scholar covers all academic disciplines
- Rate limiting is applied to prevent API abuse
"""


# =============================================================================
# Server Configuration
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(mcp.app, host="0.0.0.0", port=8000)
