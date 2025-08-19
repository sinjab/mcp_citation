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
        return {"error": "scholarly library not available. Please install with: pip install scholarly"}
    
    if not author_name or not author_name.strip():
        return {"error": "Empty author name provided"}
    
    try:
        # Search for the author
        search_query = scholarly.search_author(author_name.strip())
        
        try:
            author = next(search_query)
        except StopIteration:
            return {
                "error": f"No author found with name: {author_name}",
                "note": "This may be due to Google Scholar access restrictions. Author search requires unrestricted access to Google Scholar.",
                "suggestion": "Try searching for the author's papers directly using regular search instead."
            }
        
        # Fill in additional details
        try:
            filled_author = scholarly.fill(author)
        except Exception as e:
            # If fill fails, return error as expected by tests
            logging.warning(f"Failed to get detailed author info, returning basic info: {str(e)}")
            return {
                "error": f"Failed to get detailed author info: {str(e)}",
                "note": "Limited information available due to access restrictions"
            }
        
        # Extract relevant information
        author_info = {
            "name": filled_author.get("name", author_name),
            "affiliation": filled_author.get("affiliation", "N/A"),
            "interests": filled_author.get("interests", []),
            "citedby": filled_author.get("citedby", 0),
            "h_index": filled_author.get("hindex", "N/A"),
            "email": filled_author.get("email_domain", "N/A"),
            "publications": []
        }
        
        # Add publication information if available
        publications = filled_author.get("publications", [])
        for i, pub in enumerate(publications[:5]):  # Limit to top 5 publications
            try:
                pub_info = {
                    "title": pub.get("bib", {}).get("title", "N/A"),
                    "year": pub.get("bib", {}).get("pub_year", "N/A"),
                    "citations": pub.get("num_citations", 0),
                    "venue": pub.get("bib", {}).get("venue", "N/A")
                }
                author_info["publications"].append(pub_info)
            except Exception as e:
                logging.warning(f"Error processing publication {i}: {str(e)}")
                continue
        
        return author_info
        
    except Exception as e:
        logging.error(f"Error retrieving author information: {str(e)}")
        return {
            "error": f"An error occurred while retrieving author information: {str(e)}",
            "note": "This is often due to Google Scholar access restrictions or rate limiting.",
            "suggestion": "Try again later or search for the author's papers using regular search."
        }
