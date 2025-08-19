"""
Citation formatting functionality.

This module provides citation formatting in various academic styles
and bibliography generation capabilities.
"""

from typing import Any, Dict, List


def format_citation(article_data: Dict[str, Any], style: str = "apa") -> str:
    """
    Format article data into a citation string.
    
    Args:
        article_data: Dictionary containing article information
        style: Citation style (apa, mla, chicago, etc.)
        
    Returns:
        Formatted citation string
    """
    if style.lower() == "apa":
        # Basic APA format
        title = article_data.get('title', 'Unknown Title')
        authors = article_data.get('authors', 'Unknown Authors')
        url = article_data.get('url', '')
        
        if url and url != 'No link available':
            return f"{authors}. ({article_data.get('year', 'n.d.')}). {title}. Retrieved from {url}"
        else:
            return f"{authors}. ({article_data.get('year', 'n.d.')}). {title}."
    
    elif style.lower() == "mla":
        # Basic MLA format
        title = article_data.get('title', 'Unknown Title')
        authors = article_data.get('authors', 'Unknown Authors')
        url = article_data.get('url', '')
        
        if url and url != 'No link available':
            return f'"{title}." {authors}. Web. {article_data.get("year", "n.d.")}. <{url}>.'
        else:
            return f'"{title}." {authors}. {article_data.get("year", "n.d.")}.'
    
    elif style.lower() == "chicago":
        # Basic Chicago format
        title = article_data.get('title', 'Unknown Title')
        authors = article_data.get('authors', 'Unknown Authors')
        url = article_data.get('url', '')
        
        if url and url != 'No link available':
            return f'{authors}. "{title}." {article_data.get("year", "n.d.")}. {url}.'
        else:
            return f'{authors}. "{title}." {article_data.get("year", "n.d.")}.'
    
    else:
        # Default format
        return f"{article_data.get('authors', 'Unknown Authors')}. {article_data.get('title', 'Unknown Title')}"


def create_bibliography(articles: List[Dict[str, Any]], style: str = "apa") -> List[str]:
    """
    Create a bibliography from a list of articles.
    
    Args:
        articles: List of article dictionaries
        style: Citation style to use
        
    Returns:
        List of formatted citations
    """
    citations = []
    for article in articles:
        citation = format_citation(article, style)
        citations.append(citation)
    return citations
