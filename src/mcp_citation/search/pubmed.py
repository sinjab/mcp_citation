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
                    try:
                        article_data = fetch_response.json()
                        article = article_data.get('result', {}).get(pmid, {})
                        
                        if article:
                            # Extract title
                            title = article.get('title', 'No title available')
                            if isinstance(title, list):
                                title = ' '.join(title)
                            title = clean_text(str(title))
                            
                            # Extract authors - handle different formats
                            authors = 'No authors available'
                            if 'authors' in article and article['authors']:
                                try:
                                    author_list = article['authors']
                                    if isinstance(author_list, list) and len(author_list) > 0:
                                        if isinstance(author_list[0], dict):
                                            authors = author_list[0].get('name', 'No authors available')
                                        else:
                                            authors = str(author_list[0])
                                    else:
                                        authors = str(author_list)
                                except (IndexError, KeyError, TypeError):
                                    pass
                            elif 'authorlist' in article:
                                try:
                                    authors = ', '.join([author.get('name', '') for author in article['authorlist'][:3]])
                                except (TypeError, KeyError):
                                    pass
                            
                            authors = clean_text(str(authors))
                            
                            # Extract abstract
                            abstract = article.get('abstract', 'No abstract available')
                            if isinstance(abstract, list):
                                abstract = ' '.join(abstract)
                            abstract = clean_text(str(abstract))
                            
                            # Extract year
                            year = None
                            if 'pubdate' in article and article['pubdate']:
                                try:
                                    pub_date = str(article['pubdate'])
                                    # Extract year from various date formats
                                    import re
                                    year_match = re.search(r'\b(19|20)\d{2}\b', pub_date)
                                    if year_match:
                                        year = year_match.group()
                                except:
                                    pass
                            
                            result_data = {
                                'title': title,
                                'authors': authors,
                                'abstract': abstract,
                                'url': f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                                'source': 'PubMed',
                                'year': year,
                                'pmid': pmid
                            }
                            
                            if validate_citation_data(result_data):
                                results.append(result_data)
                    
                    except (ValueError, KeyError, TypeError) as e:
                        logger.error(f"Error parsing PubMed article data for {pmid}: {str(e)}")
                        continue
                
            except Exception as e:
                logger.error(f"Error fetching PubMed article {pmid}: {str(e)}")
                continue
        
        return results
        
    except Exception as e:
        logger.error(f"PubMed search failed: {str(e)}")
        return []
