"""
Google Scholar search functionality.

This module provides search capabilities for Google Scholar,
including basic and advanced search with filters.
"""

import logging
from typing import Any, List, Dict, Optional, Tuple
from bs4 import BeautifulSoup

from .base import _make_request, _parse_google_scholar_results

# Set up logging
logger = logging.getLogger(__name__)


def google_scholar_search(query: str, num_results: int = 5) -> List[Dict[str, Any]]:
    """
    Search Google Scholar using a simple keyword query.
    
    Args:
        query: The search query (e.g., paper title or author)
        num_results: The number of results to retrieve
        
    Returns:
        List of dictionaries containing search results
    """
    if not query or not query.strip():
        logger.error("Empty or invalid search query")
        return []
    
    # Prepare the search URL with proper encoding
    import urllib.parse
    encoded_query = urllib.parse.quote_plus(query.strip())
    search_url = f"https://scholar.google.com/scholar?q={encoded_query}&hl=en&num={num_results}"
    
    try:
        logger.info(f"Making request to: {search_url}")
        
        # Send the GET request to Google Scholar
        response = _make_request(search_url)
        
        if not response or response.status_code != 200:
            logger.error(f"Failed to get valid response from Google Scholar: {response.status_code if response else 'No response'}")
            return []
        
        # Parse the HTML content using BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Check if we got blocked
        if "unusual traffic" in response.text.lower() or "captcha" in response.text.lower() or "security check" in response.text.lower():
            logger.error("Google Scholar blocked request - unusual traffic/captcha detected")
            return []
        
        # Parse and return results
        results = _parse_google_scholar_results(soup, num_results)
        logger.info(f"Parsed {len(results)} results from Google Scholar")
        return results
        
    except Exception as e:
        logger.error(f"Error in Google Scholar search: {str(e)}")
        return []


def advanced_google_scholar_search(
    query: str, 
    author: Optional[str] = None, 
    year_range: Optional[Tuple[int, int]] = None, 
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """
    Search Google Scholar using advanced search filters.
    
    Args:
        query: The search query (e.g., paper title or topic)
        author: The author's name to filter the results
        year_range: A tuple (start_year, end_year) to filter by publication year
        num_results: The number of results to retrieve
        
    Returns:
        List of dictionaries containing search results
    """
    if not query or not query.strip():
        logger.error("Empty or invalid search query")
        return []
    
    # Validate year range if provided
    if year_range:
        if not isinstance(year_range, Tuple) or len(year_range) != 2:
            logger.error("Invalid year range format. Expected tuple (start_year, end_year)")
            return []
        start_year, end_year = year_range
        if not (isinstance(start_year, int) and isinstance(end_year, int) and start_year <= end_year):
            logger.error("Invalid year range values")
            return []
    
    # Prepare the advanced search URL
    import urllib.parse
    
    # Build the search query parameters
    search_params = {'q': query.strip(), 'hl': 'en', 'num': str(num_results)}
    
    if author:
        search_params['as_auth'] = author.strip()
    if year_range:
        start_year, end_year = year_range
        search_params['as_ylo'] = str(start_year)  # Start year
        search_params['as_yhi'] = str(end_year)  # End year
    
    # Encode the search parameters into the URL
    search_url = "https://scholar.google.com/scholar?" + urllib.parse.urlencode(search_params)

    try:
        logger.info(f"Making advanced search request to: {search_url}")
        
        # Send the GET request to Google Scholar
        response = _make_request(search_url)
        
        if not response or response.status_code != 200:
            logger.error(f"Failed to get valid response from Google Scholar: {response.status_code if response else 'No response'}")
            return []
        
        # Parse the HTML content using BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Check if we got blocked
        if "unusual traffic" in response.text.lower() or "captcha" in response.text.lower() or "security check" in response.text.lower():
            logger.error("Google Scholar blocked advanced search request - unusual traffic/captcha detected")
            return []
        
        # Parse results and add filter information
        results = _parse_google_scholar_results(soup, num_results)
        
        # Add filter information to results
        for result in results:
            result['filters'] = {
                'author': author,
                'year_range': year_range
            }
        
        logger.info(f"Parsed {len(results)} results from advanced search")
        return results
        
    except Exception as e:
        logger.error(f"Error in advanced Google Scholar search: {str(e)}")
        return []
