"""
Scopus search functionality.

This module provides search capabilities for Scopus using the Elsevier API,
including basic and advanced search with filters.
"""

import logging
import os
import time
from typing import Any, List, Dict, Optional, Tuple
import requests
import pandas as pd

from .base import _rate_limit
from ..config import SEARCH_TIMEOUT, MAX_RETRIES

# Set up logging
logger = logging.getLogger(__name__)

# Configuration
SCOPUS_API_KEY = os.getenv("SCOPUS_API_KEY")
BASE_URL = "https://api.elsevier.com/content/search/scopus"
DEFAULT_FIELDS = 'dc:title,prism:publicationName,citedby-count,dc:creator,prism:coverDate,prism:doi,eid'

# Create a single Session object to reuse connections and headers
session = requests.Session()
if SCOPUS_API_KEY:
    session.headers.update({
        'X-ELS-APIKey': SCOPUS_API_KEY,
        'Accept': 'application/json'
    })


def _make_scopus_request(url: str, params: Dict[str, Any] = None) -> Optional[requests.Response]:
    """
    Make a rate-limited Scopus API request with retry logic.
    
    Args:
        url: URL to request
        params: Query parameters
        
    Returns:
        Response object or None if all retries fail
    """
    if not SCOPUS_API_KEY:
        logger.error("Scopus API key not configured")
        return None
    
    # Apply rate limiting
    _rate_limit()
    
    for attempt in range(MAX_RETRIES):
        try:
            # Additional rate limiting between attempts
            if attempt > 0:
                _rate_limit()
                time.sleep(attempt * 2)  # Exponential backoff
            
            response = session.get(url, params=params, timeout=SEARCH_TIMEOUT)
            
            if response.status_code == 200:
                return response
            elif response.status_code == 401:  # Unauthorized
                logger.error("Scopus API key invalid or expired")
                break
            elif response.status_code == 429:  # Rate limited
                if attempt < MAX_RETRIES - 1:
                    logger.warning(f"Rate limited, waiting before retry {attempt + 1}")
                    time.sleep(10 * (attempt + 1))
                    continue
                else:
                    logger.error("Rate limited after all retries")
                    break
            elif response.status_code == 403:  # Forbidden
                logger.error(f"Access forbidden by Scopus API: {response.status_code}")
                break
            else:
                logger.error(f"HTTP {response.status_code}: {url}")
                if attempt < MAX_RETRIES - 1:
                    continue
                break
                
        except requests.exceptions.Timeout:
            logger.error(f"Request timeout on attempt {attempt + 1}")
            if attempt == MAX_RETRIES - 1:
                break
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error on attempt {attempt + 1}: {str(e)}")
            if attempt == MAX_RETRIES - 1:
                break
    
    return None


def _parse_scopus_entry(entry: Dict[str, Any]) -> Dict[str, Any]:
    """
    Parse a single Scopus entry into standardized format.
    
    Args:
        entry: Raw Scopus entry data
        
    Returns:
        Parsed result dictionary
    """
    # Handle date parsing - Scopus returns date as list with @full attribute
    date = 'N/A'
    if 'prism:coverDate' in entry and entry['prism:coverDate']:
        if isinstance(entry['prism:coverDate'], list) and len(entry['prism:coverDate']) > 0:
            date_obj = entry['prism:coverDate'][0]
            if isinstance(date_obj, dict) and '@full' in date_obj:
                date = date_obj['@full']
            elif isinstance(date_obj, str):
                date = date_obj
        elif isinstance(entry['prism:coverDate'], str):
            date = entry['prism:coverDate']
    
    # Handle authors - Scopus returns as string
    authors = entry.get('dc:creator', 'N/A')
    if authors and authors != 'N/A':
        # Clean up author string
        authors = authors.strip()
    
    # Handle citations
    citations = entry.get('citedby-count', 'N/A')
    if citations and citations != 'N/A':
        try:
            citations = int(citations)
        except (ValueError, TypeError):
            citations = 'N/A'
    
    return {
        'title': entry.get('dc:title', 'N/A'),
        'journal': entry.get('prism:publicationName', 'N/A'),
        'authors': authors,
        'date': date,
        'citations': citations,
        'doi': entry.get('prism:doi', 'N/A'),
        'eid': entry.get('eid', 'N/A'),
        'source': 'Scopus'
    }


def scopus_search(query: str, num_results: int = 5) -> List[Dict[str, Any]]:
    """
    Search Scopus using a simple keyword query.
    
    Args:
        query: The search query (e.g., paper title or topic)
        num_results: The number of results to retrieve
        
    Returns:
        List of dictionaries containing search results
    """
    if not query or not query.strip():
        logger.error("Empty or invalid search query")
        return []
    
    if not SCOPUS_API_KEY:
        logger.error("Scopus API key not configured")
        return []
    
    # Limit results to reasonable range
    num_results = min(max(num_results, 1), 50)
    
    try:
        logger.info(f"Making Scopus search request for: {query}")
        
        # Prepare search parameters
        params = {
            'query': query.strip(),
            'count': num_results,
            'field': DEFAULT_FIELDS,
            'view': 'STANDARD',
            'start': 0
        }
        
        # Make the request
        response = _make_scopus_request(BASE_URL, params)
        
        if not response:
            logger.error("Failed to get valid response from Scopus API")
            return []
        
        # Parse the JSON response
        data = response.json()
        
        if 'search-results' not in data:
            logger.error("Invalid response format from Scopus API")
            return []
        
        # Extract entries
        entries = data['search-results'].get('entry', [])
        total_results = int(data['search-results'].get('opensearch:totalResults', 0))
        
        logger.info(f"Found {total_results} total results, returning {len(entries)}")
        
        # Parse and return results
        results = []
        for entry in entries:
            parsed_entry = _parse_scopus_entry(entry)
            if parsed_entry['title'] != 'N/A':  # Only add entries with titles
                results.append(parsed_entry)
        
        return results[:num_results]
        
    except Exception as e:
        logger.error(f"Error in Scopus search: {str(e)}")
        return []


def advanced_scopus_search(
    query: str,
    author: Optional[str] = None,
    year_range: Optional[Tuple[int, int]] = None,
    journal: Optional[str] = None,
    num_results: int = 5
) -> List[Dict[str, Any]]:
    """
    Search Scopus using advanced search filters.
    
    Args:
        query: The search query (e.g., paper title or topic)
        author: The author's name to filter the results
        year_range: A tuple (start_year, end_year) to filter by publication year
        journal: The journal name to filter the results
        num_results: The number of results to retrieve
        
    Returns:
        List of dictionaries containing search results
    """
    if not query or not query.strip():
        logger.error("Empty or invalid search query")
        return []
    
    if not SCOPUS_API_KEY:
        logger.error("Scopus API key not configured")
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
    
    # Build advanced query string
    advanced_query = query.strip()
    
    if author:
        advanced_query += f' AND AUTHOR-NAME("{author.strip()}")'
    
    if year_range:
        start_year, end_year = year_range
        advanced_query += f' AND PUBYEAR > {start_year} AND PUBYEAR < {end_year}'
    
    if journal:
        advanced_query += f' AND PUBLICATION-NAME("{journal.strip()}")'
    
    # Limit results to reasonable range
    num_results = min(max(num_results, 1), 50)
    
    try:
        logger.info(f"Making advanced Scopus search request for: {advanced_query}")
        
        # Prepare search parameters
        params = {
            'query': advanced_query,
            'count': num_results,
            'field': DEFAULT_FIELDS,
            'view': 'STANDARD',
            'start': 0
        }
        
        # Make the request
        response = _make_scopus_request(BASE_URL, params)
        
        if not response:
            logger.error("Failed to get valid response from Scopus API")
            return []
        
        # Parse the JSON response
        data = response.json()
        
        if 'search-results' not in data:
            logger.error("Invalid response format from Scopus API")
            return []
        
        # Extract entries
        entries = data['search-results'].get('entry', [])
        total_results = int(data['search-results'].get('opensearch:totalResults', 0))
        
        logger.info(f"Found {total_results} total results, returning {len(entries)}")
        
        # Parse and return results
        results = []
        for entry in entries:
            parsed_entry = _parse_scopus_entry(entry)
            if parsed_entry['title'] != 'N/A':  # Only add entries with titles
                # Add filter information
                parsed_entry['filters'] = {
                    'author': author,
                    'year_range': year_range,
                    'journal': journal
                }
                results.append(parsed_entry)
        
        return results[:num_results]
        
    except Exception as e:
        logger.error(f"Error in advanced Scopus search: {str(e)}")
        return []


def scopus_paginated_search(query: str, max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Perform a paginated Scopus search to retrieve all desired results.
    
    Args:
        query: The Scopus search query string
        max_results: The maximum number of results to fetch
        
    Returns:
        List of dictionaries containing all fetched results
    """
    if not query or not query.strip():
        logger.error("Empty or invalid search query")
        return []
    
    if not SCOPUS_API_KEY:
        logger.error("Scopus API key not configured")
        return []
    
    # Limit results to reasonable range
    max_results = min(max(max_results, 1), 100)
    
    all_entries = []
    page_size = 25  # Scopus API recommended page size
    
    try:
        logger.info(f"Starting paginated Scopus search for: {query}")
        
        # Make the first request to get the total number of results
        params = {
            'query': query.strip(),
            'count': page_size,
            'field': DEFAULT_FIELDS,
            'view': 'STANDARD',
            'start': 0
        }
        
        response = _make_scopus_request(BASE_URL, params)
        
        if not response:
            logger.error("Failed to get initial response from Scopus API")
            return []
        
        data = response.json()
        
        if 'search-results' not in data:
            logger.error("Invalid response format from Scopus API")
            return []
        
        total_results = int(data['search-results'].get('opensearch:totalResults', 0))
        
        logger.info(f"Query successful. Total results available: {total_results}")
        
        if total_results == 0:
            return []
        
        # Add the first page of results
        all_entries.extend(data['search-results'].get('entry', []))
        
        # Determine how many results to actually fetch
        results_to_fetch = min(max_results, total_results)
        
        # Loop to get the remaining pages
        for start_index in range(page_size, results_to_fetch, page_size):
            logger.info(f"Fetching results from index {start_index}...")
            params['start'] = start_index
            
            response = _make_scopus_request(BASE_URL, params)
            
            if not response:
                logger.warning(f"Failed to fetch page at index {start_index}")
                break
            
            data = response.json()
            page_entries = data['search-results'].get('entry', [])
            all_entries.extend(page_entries)
            
            # Be a good API citizen and add a small delay
            time.sleep(0.5)
        
        # Process all collected entries
        results = []
        for entry in all_entries:
            parsed_entry = _parse_scopus_entry(entry)
            if parsed_entry['title'] != 'N/A':  # Only add entries with titles
                results.append(parsed_entry)
        
        logger.info(f"Total results processed: {len(results)}")
        return results[:max_results]
        
    except Exception as e:
        logger.error(f"Error in paginated Scopus search: {str(e)}")
        return []
