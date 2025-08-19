"""
PubMed search functionality.

This module provides search capabilities for PubMed,
the National Library of Medicine's database of biomedical literature.
"""

import logging
from typing import Any, List, Dict

from .base import _make_request
from ..config import PUBMED_BASE_URL, PUBMED_TOOL_NAME, PUBMED_EMAIL
from ..utils.text_processing import clean_text
from ..utils.validation import validate_citation_data

# Set up logging
logger = logging.getLogger(__name__)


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
    search_url = f"{PUBMED_BASE_URL}esearch.fcgi"
    
    params = {
        'db': 'pubmed',
        'term': query,
        'retmax': num_results,
        'retmode': 'json',
        'tool': PUBMED_TOOL_NAME,
        'email': PUBMED_EMAIL  # Required by NCBI
    }
    
    try:
        response = _make_request(search_url, params=params)
        
        # Parse the search results
        search_data = response.json()
        id_list = search_data.get('esearchresult', {}).get('idlist', [])
        
        if not id_list:
            return []
        
        # Fetch details for each article
        results = []
        fetch_url = f"{PUBMED_BASE_URL}esummary.fcgi"
        
        for pmid in id_list[:num_results]:
            fetch_params = {
                'db': 'pubmed',
                'id': pmid,
                'retmode': 'json',
                'tool': PUBMED_TOOL_NAME,
                'email': PUBMED_EMAIL
            }
            
            try:
                fetch_response = _make_request(fetch_url, params=fetch_params)
                
                if fetch_response.status_code == 200:
                    article_data = fetch_response.json()
                    article = article_data.get('result', {}).get(pmid, {})
                    
                    if article:
                        result_data = {
                            'title': clean_text(article.get('title', 'No title available')),
                            'authors': clean_text(article.get('authors', [{}])[0].get('name', 'No authors available') if article.get('authors') else 'No authors available'),
                            'abstract': clean_text(article.get('abstract', 'No abstract available')),
                            'url': f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                            'source': 'PubMed',
                            'year': article.get('pubdate', '')[:4] if article.get('pubdate') else None,
                            'pmid': pmid
                        }
                        
                        if validate_citation_data(result_data):
                            results.append(result_data)
                
            except Exception as e:
                logger.error(f"Error fetching PubMed article {pmid}: {str(e)}")
                continue
        
        return results
        
    except Exception as e:
        logger.error(f"PubMed search failed: {str(e)}")
        return []
