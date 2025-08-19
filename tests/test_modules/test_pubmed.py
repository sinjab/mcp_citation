"""
Tests for PubMed search functionality.

This module tests the PubMed search implementation.
"""

import pytest
from unittest.mock import Mock, patch

from src.mcp_citation.search.pubmed import pubmed_search


class TestPubMedSearch:
    """Test PubMed search functionality."""
    
    @patch('src.mcp_citation.search.pubmed._make_request')
    def test_pubmed_search_success(self, mock_get):
        """Test successful PubMed search."""
        # Mock search response
        search_response = Mock()
        search_response.status_code = 200
        search_response.json.return_value = {
            'esearchresult': {
                'idlist': ['12345', '67890']
            }
        }
        
        # Mock article details response
        article_response = Mock()
        article_response.status_code = 200
        article_response.json.return_value = {
            'result': {
                '12345': {
                    'title': 'Test Medical Paper',
                    'authors': [{'name': 'Dr. Smith'}],
                    'abstract': 'Medical research abstract',
                    'pubdate': '2023'
                }
            }
        }
        
        mock_get.side_effect = [search_response, article_response]
        
        results = pubmed_search("cancer research", 1)
        
        assert len(results) == 1
        assert results[0]['title'] == "Test Medical Paper"
        assert results[0]['source'] == "PubMed"
        assert results[0]['pmid'] == "12345"
        assert results[0]['year'] == "2023"
    
    @patch('src.mcp_citation.search.pubmed._make_request')
    def test_pubmed_search_no_results(self, mock_get):
        """Test PubMed search with no results."""
        search_response = Mock()
        search_response.status_code = 200
        search_response.json.return_value = {
            'esearchresult': {
                'idlist': []
            }
        }
        
        mock_get.return_value = search_response
        
        results = pubmed_search("nonexistent query", 1)
        assert results == []
    
    @patch('src.mcp_citation.search.pubmed._make_request')
    def test_pubmed_search_http_error(self, mock_get):
        """Test PubMed search with HTTP error."""
        mock_get.side_effect = Exception("HTTP 500 error")
        
        results = pubmed_search("test query", 1)
        assert results == []
    
    def test_pubmed_search_invalid_query(self):
        """Test PubMed search with invalid query."""
        results = pubmed_search("", 1)
        assert results == []
        
        results = pubmed_search(None, 1)
        assert results == []
    
    @patch('src.mcp_citation.search.pubmed._make_request')
    def test_pubmed_search_article_fetch_error(self, mock_get):
        """Test PubMed search with article fetch error."""
        # Mock successful search response
        search_response = Mock()
        search_response.status_code = 200
        search_response.json.return_value = {
            'esearchresult': {
                'idlist': ['12345']
            }
        }
        
        # Mock failed article fetch
        mock_get.side_effect = [search_response, Exception("Fetch failed")]
        
        results = pubmed_search("test query", 1)
        assert results == []
    
    @patch('src.mcp_citation.search.pubmed._make_request')
    def test_pubmed_search_multiple_articles(self, mock_get):
        """Test PubMed search with multiple articles."""
        # Mock search response
        search_response = Mock()
        search_response.status_code = 200
        search_response.json.return_value = {
            'esearchresult': {
                'idlist': ['12345', '67890']
            }
        }
        
        # Mock article details responses (one for each article ID)
        article_response_1 = Mock()
        article_response_1.status_code = 200
        article_response_1.json.return_value = {
            'result': {
                '12345': {
                    'title': 'Paper 1',
                    'authors': [{'name': 'Author 1'}],
                    'abstract': 'Abstract 1',
                    'pubdate': '2023'
                }
            }
        }
        
        article_response_2 = Mock()
        article_response_2.status_code = 200
        article_response_2.json.return_value = {
            'result': {
                '67890': {
                    'title': 'Paper 2',
                    'authors': [{'name': 'Author 2'}],
                    'abstract': 'Abstract 2',
                    'pubdate': '2022'
                }
            }
        }
        
        # First call is search, then two article fetches
        mock_get.side_effect = [search_response, article_response_1, article_response_2]
        
        results = pubmed_search("medical research", 2)
        
        assert len(results) == 2
        assert results[0]['title'] == "Paper 1"
        assert results[1]['title'] == "Paper 2"
    
    @patch('src.mcp_citation.search.pubmed._make_request')
    def test_pubmed_search_missing_article_data(self, mock_get):
        """Test PubMed search with missing article data."""
        # Mock search response
        search_response = Mock()
        search_response.status_code = 200
        search_response.json.return_value = {
            'esearchresult': {
                'idlist': ['12345']
            }
        }
        
        # Mock article response with missing data
        article_response = Mock()
        article_response.status_code = 200
        article_response.json.return_value = {
            'result': {
                '12345': {
                    # Missing title and authors
                    'abstract': 'Only abstract available',
                    'pubdate': '2023'
                }
            }
        }
        
        mock_get.side_effect = [search_response, article_response]
        
        results = pubmed_search("test query", 1)
        # Should filter out invalid results
        assert len(results) == 0
    
    @patch('src.mcp_citation.search.pubmed._make_request')
    def test_pubmed_search_network_exception(self, mock_get):
        """Test PubMed search with network exception."""
        mock_get.side_effect = Exception("Network error")
        
        results = pubmed_search("test query", 1)
        assert results == []
    
    @patch('src.mcp_citation.search.pubmed._make_request')
    def test_pubmed_search_limit_results(self, mock_get):
        """Test PubMed search respects result limit."""
        # Mock search response with many IDs
        search_response = Mock()
        search_response.status_code = 200
        search_response.json.return_value = {
            'esearchresult': {
                'idlist': [str(i) for i in range(1, 21)]  # 20 IDs
            }
        }
        
        # Mock article responses for first 5 IDs
        article_responses = []
        for i in range(1, 6):  # First 5 IDs
            article_response = Mock()
            article_response.status_code = 200
            article_response.json.return_value = {
                'result': {
                    str(i): {
                        'title': f'Test Paper {i}',
                        'authors': [{'name': f'Test Author {i}'}],
                        'abstract': f'Test abstract {i}',
                        'pubdate': '2023'
                    }
                }
            }
            article_responses.append(article_response)
        
        # First call is search, then 5 article fetches
        mock_get.side_effect = [search_response] + article_responses
        
        # Request only 5 results
        results = pubmed_search("test query", 5)
        
        # Should process first 5 IDs
        assert len(results) == 5
        assert mock_get.call_count == 6  # Search + 5 article fetches
