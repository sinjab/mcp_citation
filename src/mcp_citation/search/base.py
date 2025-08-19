"""
Base search functionality and common utilities.

This module contains common search functionality used across
different search implementations.
"""

import time
import logging
from typing import Any, Dict, List
import requests
from bs4 import BeautifulSoup

from ..config import RATE_LIMIT_DELAY, MAX_RETRIES, USER_AGENT, SEARCH_TIMEOUT
from ..utils.text_processing import clean_text, extract_year_from_authors
from ..utils.validation import validate_citation_data

# Set up logging
logger = logging.getLogger(__name__)


def _rate_limit():
    """Simple rate limiting to prevent API abuse"""
    time.sleep(RATE_LIMIT_DELAY)


def _make_request(url: str, params: Dict[str, Any] = None, headers: Dict[str, str] = None) -> requests.Response:
    """
    Make a rate-limited HTTP request with retry logic.
    
    Args:
        url: URL to request
        params: Query parameters
        headers: Request headers
        
    Returns:
        Response object
        
    Raises:
        requests.RequestException: If all retries fail
    """
    if headers is None:
        headers = {"User-Agent": USER_AGENT}
    
    for attempt in range(MAX_RETRIES):
        try:
            # Rate limiting between attempts
            if attempt > 0:
                _rate_limit()
            
            response = requests.get(url, params=params, headers=headers, timeout=SEARCH_TIMEOUT)
            
            if response.status_code == 200:
                return response
            elif response.status_code == 429:  # Rate limited
                if attempt < MAX_RETRIES - 1:
                    continue
                else:
                    logger.error("Rate limited after all retries")
                    break
            else:
                logger.error(f"HTTP {response.status_code}: {url}")
                break
                
        except requests.exceptions.Timeout:
            logger.error(f"Request timeout on attempt {attempt + 1}")
            if attempt == MAX_RETRIES - 1:
                raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error on attempt {attempt + 1}: {str(e)}")
            if attempt == MAX_RETRIES - 1:
                raise
    
    raise requests.RequestException(f"Failed after {MAX_RETRIES} attempts")


def _parse_google_scholar_results(soup: BeautifulSoup, num_results: int) -> List[Dict[str, Any]]:
    """
    Parse Google Scholar search results from BeautifulSoup object.
    
    Args:
        soup: BeautifulSoup object of the search results page
        num_results: Maximum number of results to return
        
    Returns:
        List of parsed result dictionaries
    """
    results = []
    count = 0
    
    # Find the results on the page
    for item in soup.find_all('div', class_='gs_ri'):
        if count >= num_results:
            break

        title_tag = item.find('h3', class_='gs_rt')
        title = clean_text(title_tag.get_text()) if title_tag else 'No title available'

        link = title_tag.find('a')['href'] if title_tag and title_tag.find('a') else 'No link available'

        authors_tag = item.find('div', class_='gs_a')
        authors_text = authors_tag.get_text() if authors_tag else 'No authors available'
        authors = clean_text(authors_text)
        
        # Extract year from authors text
        year = extract_year_from_authors(authors_text)

        abstract_tag = item.find('div', class_='gs_rs')
        abstract = clean_text(abstract_tag.get_text()) if abstract_tag else 'No abstract available'

        result_data = {
            'title': title,
            'authors': authors,
            'abstract': abstract,
            'url': link,
            'source': 'Google Scholar',
            'year': year
        }
        
        # Only add valid results
        if validate_citation_data(result_data):
            results.append(result_data)
            count += 1

    return results
