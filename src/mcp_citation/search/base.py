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
        headers = {
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0"
        }
    
    # Always apply rate limiting before first request
    _rate_limit()
    
    for attempt in range(MAX_RETRIES):
        try:
            # Additional rate limiting between attempts
            if attempt > 0:
                _rate_limit()
                time.sleep(attempt * 3)  # Longer exponential backoff
            
            response = requests.get(url, params=params, headers=headers, timeout=SEARCH_TIMEOUT)
            
            if response.status_code == 200:
                return response
            elif response.status_code == 429:  # Rate limited
                if attempt < MAX_RETRIES - 1:
                    logger.warning(f"Rate limited, waiting before retry {attempt + 1}")
                    time.sleep(10 * (attempt + 1))  # Much longer delay for rate limits
                    continue
                else:
                    logger.error("Rate limited after all retries")
                    break
            elif response.status_code == 403:  # Forbidden - likely blocked
                logger.error(f"Blocked by server (403): {url}")
                break
            else:
                logger.error(f"HTTP {response.status_code}: {url}")
                if attempt < MAX_RETRIES - 1:
                    continue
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
    
    # Check if page has any content
    if not soup or not soup.find('body'):
        logger.error("No valid HTML content found")
        return []
    
    # Find the results on the page - try multiple selectors
    result_items = soup.find_all('div', class_='gs_ri')
    if not result_items:
        # Try alternative selector
        result_items = soup.find_all('div', {'data-lid': True})
    if not result_items:
        # Try another alternative
        result_items = soup.find_all('div', class_='gs_r')
    
    if not result_items:
        logger.warning("No result items found in Google Scholar response")
        return []
    
    logger.info(f"Found {len(result_items)} potential result items")
    
    # Find the results on the page
    for item in result_items:
        if count >= num_results:
            break

        try:
            # Try multiple approaches to find title
            title_tag = item.find('h3', class_='gs_rt')
            if not title_tag:
                title_tag = item.find('h3')
            if not title_tag:
                title_tag = item.find('a')
            
            title = clean_text(title_tag.get_text()) if title_tag else 'No title available'
            
            # Skip if no meaningful title
            if not title or title == 'No title available' or len(title) < 3:
                continue

            # Get link
            link = 'No link available'
            if title_tag:
                link_tag = title_tag.find('a')
                if link_tag and link_tag.get('href'):
                    link = link_tag['href']
                    # Handle relative URLs
                    if link.startswith('/'):
                        link = 'https://scholar.google.com' + link

            # Get authors information
            authors_tag = item.find('div', class_='gs_a')
            authors_text = authors_tag.get_text() if authors_tag else 'No authors available'
            authors = clean_text(authors_text)
            
            # Extract year from authors text
            year = extract_year_from_authors(authors_text)

            # Get abstract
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
                logger.debug(f"Added result {count}: {title}")
            else:
                logger.debug(f"Skipped invalid result: {title}")
                
        except Exception as e:
            logger.warning(f"Error parsing result item: {str(e)}")
            continue

    logger.info(f"Successfully parsed {len(results)} valid results")
    return results
