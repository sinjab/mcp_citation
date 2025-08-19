"""
Citation management module for MCP Citation Server.

This module provides functionality for searching academic sources,
managing citations, and retrieving author information.
"""

import requests
from bs4 import BeautifulSoup
import time
import re
from typing import Any, List, Dict, Optional, Union
import logging

# Set up logging
logger = logging.getLogger(__name__)

try:
    from scholarly import scholarly
    SCHOLARLY_AVAILABLE = True
except ImportError:
    SCHOLARLY_AVAILABLE = False
    logger.warning("scholarly library not available. Author search functionality will be limited.")

# Rate limiting configuration
RATE_LIMIT_DELAY = 1.0  # seconds between requests
MAX_RETRIES = 3

def _rate_limit():
    """Simple rate limiting to prevent API abuse"""
    time.sleep(RATE_LIMIT_DELAY)

def _validate_citation_data(data: Dict[str, Any]) -> bool:
    """
    Validate citation data for completeness and quality.
    
    Args:
        data: Citation data dictionary
        
    Returns:
        True if data is valid, False otherwise
    """
    if not data:
        return False
    
    required_fields = ['title', 'authors']
    for field in required_fields:
        if field not in data or not data[field] or data[field] == 'No title available':
            return False
    
    # Validate title length
    if len(data.get('title', '')) < 3:
        return False
    
    return True

def _extract_year_from_authors(authors_text: str) -> Optional[str]:
    """
    Extract publication year from authors text.
    
    Args:
        authors_text: Text containing authors and publication info
        
    Returns:
        Publication year as string or None if not found
    """
    if not authors_text:
        return None
    
    # Look for 4-digit year patterns
    year_pattern = r'\b(19|20)\d{2}\b'
    match = re.search(year_pattern, authors_text)
    if match:
        return match.group()
    return None

def _clean_text(text: str) -> str:
    """
    Clean and normalize text content.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace and normalize
    cleaned = re.sub(r'\s+', ' ', text.strip())
    return cleaned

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
    
    # Prepare the search URL
    search_url = f"https://scholar.google.com/scholar?q={query.replace(' ', '+')}"
    
    # Set up headers to mimic a real browser request
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    for attempt in range(MAX_RETRIES):
        try:
            # Rate limiting
            if attempt > 0:
                _rate_limit()
            
            # Send the GET request to Google Scholar
            response = requests.get(search_url, headers=headers, timeout=30)
            
            # Check if the request was successful
            if response.status_code != 200:
                logger.error(f"Failed to fetch data. HTTP Status code: {response.status_code}")
                if response.status_code == 429:  # Rate limited
                    if attempt < MAX_RETRIES - 1:
                        continue
                return []

            # Parse the HTML content using BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')

            # Find all the articles in the search results
            results = []
            count = 0

            # Find the results on the page
            for item in soup.find_all('div', class_='gs_ri'):
                if count >= num_results:
                    break

                title_tag = item.find('h3', class_='gs_rt')
                title = _clean_text(title_tag.get_text()) if title_tag else 'No title available'

                link = title_tag.find('a')['href'] if title_tag and title_tag.find('a') else 'No link available'

                authors_tag = item.find('div', class_='gs_a')
                authors_text = authors_tag.get_text() if authors_tag else 'No authors available'
                authors = _clean_text(authors_text)
                
                # Extract year from authors text
                year = _extract_year_from_authors(authors_text)

                abstract_tag = item.find('div', class_='gs_rs')
                abstract = _clean_text(abstract_tag.get_text()) if abstract_tag else 'No abstract available'

                result_data = {
                    'title': title,
                    'authors': authors,
                    'abstract': abstract,
                    'url': link,
                    'source': 'Google Scholar',
                    'year': year
                }
                
                # Only add valid results
                if _validate_citation_data(result_data):
                    results.append(result_data)
                    count += 1

            return results
            
        except requests.exceptions.Timeout:
            logger.error(f"Request timeout on attempt {attempt + 1}")
            if attempt == MAX_RETRIES - 1:
                return []
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error on attempt {attempt + 1}: {str(e)}")
            if attempt == MAX_RETRIES - 1:
                return []
        except Exception as e:
            logger.error(f"Error in Google Scholar search: {str(e)}")
            return []

    return []

def advanced_google_scholar_search(
    query: str, 
    author: Optional[str] = None, 
    year_range: Optional[tuple] = None, 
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
        if not isinstance(year_range, tuple) or len(year_range) != 2:
            logger.error("Invalid year range format. Expected tuple (start_year, end_year)")
            return []
        start_year, end_year = year_range
        if not (isinstance(start_year, int) and isinstance(end_year, int) and start_year <= end_year):
            logger.error("Invalid year range values")
            return []
    
    # Prepare the advanced search URL
    search_url = "https://scholar.google.com/scholar?"
    
    # Build the search query
    search_params = {'q': query.replace(' ', '+')}
    if author:
        search_params['as_auth'] = author
    if year_range:
        start_year, end_year = year_range
        search_params['as_ylo'] = start_year  # Start year
        search_params['as_yhi'] = end_year  # End year
    
    # Encode the search parameters into the URL
    search_url += '&'.join([f"{key}={value}" for key, value in search_params.items()])

    # Set up headers to mimic a real browser request
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    for attempt in range(MAX_RETRIES):
        try:
            # Rate limiting
            if attempt > 0:
                _rate_limit()
            
            # Send the GET request to Google Scholar
            response = requests.get(search_url, headers=headers, timeout=30)
            
            # Check if the request was successful
            if response.status_code != 200:
                logger.error(f"Failed to fetch data. HTTP Status code: {response.status_code}")
                if response.status_code == 429:  # Rate limited
                    if attempt < MAX_RETRIES - 1:
                        continue
                return []

            # Parse the HTML content using BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')

            # Find all the articles in the search results
            results = []
            count = 0

            # Find the results on the page
            for item in soup.find_all('div', class_='gs_ri'):
                if count >= num_results:
                    break

                title_tag = item.find('h3', class_='gs_rt')
                title = _clean_text(title_tag.get_text()) if title_tag else 'No title available'

                link = title_tag.find('a')['href'] if title_tag and title_tag.find('a') else 'No link available'

                authors_tag = item.find('div', class_='gs_a')
                authors_text = authors_tag.get_text() if authors_tag else 'No authors available'
                authors = _clean_text(authors_text)
                
                # Extract year from authors text
                year = _extract_year_from_authors(authors_text)

                abstract_tag = item.find('div', class_='gs_rs')
                abstract = _clean_text(abstract_tag.get_text()) if abstract_tag else 'No abstract available'

                result_data = {
                    'title': title,
                    'authors': authors,
                    'abstract': abstract,
                    'url': link,
                    'source': 'Google Scholar',
                    'year': year,
                    'filters': {
                        'author': author,
                        'year_range': year_range
                    }
                }
                
                # Only add valid results
                if _validate_citation_data(result_data):
                    results.append(result_data)
                    count += 1

            return results
            
        except requests.exceptions.Timeout:
            logger.error(f"Request timeout on attempt {attempt + 1}")
            if attempt == MAX_RETRIES - 1:
                return []
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error on attempt {attempt + 1}: {str(e)}")
            if attempt == MAX_RETRIES - 1:
                return []
        except Exception as e:
            logger.error(f"Error in advanced Google Scholar search: {str(e)}")
            return []

    return []

def pubmed_search(query: str, num_results: int = 5) -> List[Dict[str, Any]]:
    """
    Search PubMed for biomedical literature.
    
    Args:
        query: The search query (e.g., disease, gene, author)
        num_results: The number of results to retrieve
        
    Returns:
        List of dictionaries containing search results
    """
    if not query or not query.strip():
        logger.error("Empty or invalid search query")
        return []
    
    # PubMed E-utilities API endpoint
    base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    search_url = f"{base_url}esearch.fcgi"
    
    params = {
        'db': 'pubmed',
        'term': query,
        'retmax': num_results,
        'retmode': 'json',
        'tool': 'mcp_citation',
        'email': 'citation@example.com'  # Required by NCBI
    }
    
    try:
        # Rate limiting for PubMed API
        _rate_limit()
        
        response = requests.get(search_url, params=params, timeout=30)
        
        if response.status_code != 200:
            logger.error(f"PubMed search failed. HTTP Status: {response.status_code}")
            return []
        
        # Parse the search results
        search_data = response.json()
        id_list = search_data.get('esearchresult', {}).get('idlist', [])
        
        if not id_list:
            return []
        
        # Fetch details for each article
        results = []
        fetch_url = f"{base_url}esummary.fcgi"
        
        for pmid in id_list[:num_results]:
            fetch_params = {
                'db': 'pubmed',
                'id': pmid,
                'retmode': 'json',
                'tool': 'mcp_citation',
                'email': 'citation@example.com'
            }
            
            try:
                _rate_limit()  # Rate limiting between requests
                fetch_response = requests.get(fetch_url, params=fetch_params, timeout=30)
                
                if fetch_response.status_code == 200:
                    article_data = fetch_response.json()
                    article = article_data.get('result', {}).get(pmid, {})
                    
                    if article:
                        result_data = {
                            'title': _clean_text(article.get('title', 'No title available')),
                            'authors': _clean_text(article.get('authors', [{}])[0].get('name', 'No authors available') if article.get('authors') else 'No authors available'),
                            'abstract': _clean_text(article.get('abstract', 'No abstract available')),
                            'url': f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                            'source': 'PubMed',
                            'year': article.get('pubdate', '')[:4] if article.get('pubdate') else None,
                            'pmid': pmid
                        }
                        
                        if _validate_citation_data(result_data):
                            results.append(result_data)
                
            except Exception as e:
                logger.error(f"Error fetching PubMed article {pmid}: {str(e)}")
                continue
        
        return results
        
    except Exception as e:
        logger.error(f"PubMed search failed: {str(e)}")
        return []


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
        logger.error(f"Error retrieving author information: {str(e)}")
        return {"error": f"An error occurred while retrieving author information: {str(e)}"}


def search_pubmed(query: str, num_results: int = 5) -> List[Dict[str, Any]]:
    """
    Search PubMed for medical and scientific articles.
    
    Args:
        query: The search query
        num_results: The number of results to retrieve
        
    Returns:
        List of dictionaries containing search results
    """
    # This is a placeholder for PubMed functionality
    # Would need to implement actual PubMed API integration
    return [{"error": "PubMed search not yet implemented"}]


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
    return [format_citation(article, style) for article in articles]
