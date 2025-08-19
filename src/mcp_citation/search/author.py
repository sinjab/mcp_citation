"""
Author search functionality.

This module provides capabilities for retrieving detailed
author information from Google Scholar.
"""

import logging
from typing import Any, Dict

try:
    from scholarly import scholarly
    SCHOLARLY_AVAILABLE = True
except ImportError:
    SCHOLARLY_AVAILABLE = False
    logging.warning("scholarly library not available. Author search functionality will be limited.")


def get_author_info(author_name: str) -> Dict[str, Any]:
    """
    Get detailed information about an author from Google Scholar.
    
    Args:
        author_name: Name of the author to search for
        
    Returns:
        Dictionary containing author information
    """
    if not SCHOLARLY_AVAILABLE:
        return {"error": "scholarly library not available"}
    
    try:
        search_query = scholarly.search_author(author_name)
        author = next(search_query)
        filled_author = scholarly.fill(author)
        
        # Extract relevant information
        author_info = {
            "name": filled_author.get("name", "N/A"),
            "affiliation": filled_author.get("affiliation", "N/A"),
            "interests": filled_author.get("interests", []),
            "citedby": filled_author.get("citedby", 0),
            "publications": [
                {
                    "title": pub.get("bib", {}).get("title", "N/A"),
                    "year": pub.get("bib", {}).get("pub_year", "N/A"),
                    "citations": pub.get("num_citations", 0)
                }
                for pub in filled_author.get("publications", [])[:5]  # Limit to top 5 publications
            ]
        }
        return author_info
        
    except Exception as e:
        logging.error(f"Error retrieving author information: {str(e)}")
        return {"error": f"An error occurred while retrieving author information: {str(e)}"}
