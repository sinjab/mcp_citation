"""
Tests for the MCP Citation server functionality.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import requests
from bs4 import BeautifulSoup

from src.mcp_citation.citation import (
    google_scholar_search,
    advanced_google_scholar_search,
    get_author_info,
    format_citation,
    create_bibliography,
    pubmed_search,
    _validate_citation_data,
    _extract_year_from_authors,
    _clean_text,
    _rate_limit
)


class TestUtilityFunctions:
    """Test utility functions for citation processing."""
    
    def test_validate_citation_data_valid(self):
        """Test citation data validation with valid data."""
        valid_data = {
            'title': 'Test Paper Title',
            'authors': 'John Doe, Jane Smith',
            'abstract': 'This is a test abstract',
            'url': 'http://example.com',
            'source': 'Google Scholar'
        }
        assert _validate_citation_data(valid_data) is True
    
    def test_validate_citation_data_invalid_title(self):
        """Test citation data validation with invalid title."""
        invalid_data = {
            'title': 'No title available',
            'authors': 'John Doe',
            'abstract': 'Test abstract',
            'url': 'http://example.com',
            'source': 'Google Scholar'
        }
        assert _validate_citation_data(invalid_data) is False
    
    def test_validate_citation_data_missing_fields(self):
        """Test citation data validation with missing required fields."""
        invalid_data = {
            'title': 'Test Title',
            # Missing authors
            'abstract': 'Test abstract',
            'url': 'http://example.com'
        }
        assert _validate_citation_data(invalid_data) is False
    
    def test_validate_citation_data_short_title(self):
        """Test citation data validation with title too short."""
        invalid_data = {
            'title': 'Hi',  # Too short
            'authors': 'John Doe',
            'abstract': 'Test abstract',
            'url': 'http://example.com',
            'source': 'Google Scholar'
        }
        assert _validate_citation_data(invalid_data) is False
    
    def test_extract_year_from_authors_valid(self):
        """Test year extraction from authors text."""
        authors_text = "John Doe, Jane Smith - 2023 - Journal of Testing"
        year = _extract_year_from_authors(authors_text)
        assert year == "2023"
    
    def test_extract_year_from_authors_no_year(self):
        """Test year extraction when no year is present."""
        authors_text = "John Doe, Jane Smith - Journal of Testing"
        year = _extract_year_from_authors(authors_text)
        assert year is None
    
    def test_extract_year_from_authors_empty(self):
        """Test year extraction from empty text."""
        year = _extract_year_from_authors("")
        assert year is None
    
    def test_clean_text_normal(self):
        """Test text cleaning with normal text."""
        text = "  This   is   a   test   text  "
        cleaned = _clean_text(text)
        assert cleaned == "This is a test text"
    
    def test_clean_text_empty(self):
        """Test text cleaning with empty text."""
        text = ""
        cleaned = _clean_text(text)
        assert cleaned == ""
    
    def test_clean_text_none(self):
        """Test text cleaning with None."""
        text = None
        cleaned = _clean_text(text)
        assert cleaned == ""
    
    def test_rate_limit(self):
        """Test rate limiting function."""
        import time
        start_time = time.time()
        _rate_limit()
        end_time = time.time()
        # Should take at least 1 second due to rate limiting
        assert end_time - start_time >= 1.0


class TestGoogleScholarSearch:
    """Test Google Scholar search functionality."""
    
    @patch('src.mcp_citation.citation.requests.get')
    def test_google_scholar_search_success(self, mock_get):
        """Test successful Google Scholar search."""
        # Mock HTML response
        html_content = """
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Test Paper Title</a></h3>
            <div class="gs_a">John Doe, Jane Smith - 2023 - Journal of Testing</div>
            <div class="gs_rs">This is a test abstract for the paper.</div>
        </div>
        """
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = html_content
        mock_get.return_value = mock_response
        
        results = google_scholar_search("test query", 1)
        
        assert len(results) == 1
        assert results[0]['title'] == "Test Paper Title"
        assert results[0]['authors'] == "John Doe, Jane Smith - 2023 - Journal of Testing"
        assert results[0]['year'] == "2023"
        assert results[0]['source'] == "Google Scholar"
    
    @patch('src.mcp_citation.citation.requests.get')
    def test_google_scholar_search_http_error(self, mock_get):
        """Test Google Scholar search with HTTP error."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        results = google_scholar_search("test query", 1)
        assert results == []
    
    @patch('src.mcp_citation.citation.requests.get')
    def test_google_scholar_search_rate_limited(self, mock_get):
        """Test Google Scholar search with rate limiting."""
        # First request returns 429 (rate limited)
        mock_response_429 = Mock()
        mock_response_429.status_code = 429
        
        # Second request succeeds
        mock_response_200 = Mock()
        mock_response_200.status_code = 200
        mock_response_200.text = """
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Test Paper</a></h3>
            <div class="gs_a">John Doe - 2023</div>
            <div class="gs_rs">Test abstract</div>
        </div>
        """
        
        mock_get.side_effect = [mock_response_429, mock_response_200]
        
        results = google_scholar_search("test query", 1)
        assert len(results) == 1
        assert mock_get.call_count == 2
    
    def test_google_scholar_search_invalid_query(self):
        """Test Google Scholar search with invalid query."""
        results = google_scholar_search("", 1)
        assert results == []
        
        results = google_scholar_search(None, 1)
        assert results == []
    
    @patch('src.mcp_citation.citation.requests.get')
    def test_google_scholar_search_timeout(self, mock_get):
        """Test Google Scholar search with timeout."""
        mock_get.side_effect = requests.exceptions.Timeout("Request timeout")
        
        results = google_scholar_search("test query", 1)
        assert results == []
    
    @patch('src.mcp_citation.citation.requests.get')
    def test_google_scholar_search_request_exception(self, mock_get):
        """Test Google Scholar search with request exception."""
        mock_get.side_effect = requests.exceptions.RequestException("Network error")
        
        results = google_scholar_search("test query", 1)
        assert results == []


class TestAdvancedGoogleScholarSearch:
    """Test advanced Google Scholar search functionality."""
    
    @patch('src.mcp_citation.citation.requests.get')
    def test_advanced_search_with_author_filter(self, mock_get):
        """Test advanced search with author filter."""
        html_content = """
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Deep Learning Paper</a></h3>
            <div class="gs_a">Geoffrey Hinton - 2015 - Nature</div>
            <div class="gs_rs">Deep learning breakthrough paper.</div>
        </div>
        """
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = html_content
        mock_get.return_value = mock_response
        
        results = advanced_google_scholar_search(
            "deep learning", 
            author="Geoffrey Hinton", 
            year_range=(2010, 2020), 
            num_results=1
        )
        
        assert len(results) == 1
        assert results[0]['title'] == "Deep Learning Paper"
        assert results[0]['filters']['author'] == "Geoffrey Hinton"
        assert results[0]['filters']['year_range'] == (2010, 2020)
    
    def test_advanced_search_invalid_year_range(self):
        """Test advanced search with invalid year range."""
        results = advanced_google_scholar_search(
            "test query", 
            year_range=(2020, 2010)  # Invalid: end before start
        )
        assert results == []
        
        results = advanced_google_scholar_search(
            "test query", 
            year_range="invalid"  # Invalid type
        )
        assert results == []
    
    def test_advanced_search_invalid_query(self):
        """Test advanced search with invalid query."""
        results = advanced_google_scholar_search("", 1)
        assert results == []
    
    @patch('src.mcp_citation.citation.requests.get')
    def test_advanced_search_retry_on_failure(self, mock_get):
        """Test advanced search retry mechanism."""
        # First request returns 429 (rate limited), second succeeds
        mock_response_429 = Mock()
        mock_response_429.status_code = 429
        
        mock_response_success = Mock()
        mock_response_success.status_code = 200
        mock_response_success.text = """
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Test Paper</a></h3>
            <div class="gs_a">John Doe - 2023</div>
            <div class="gs_rs">Test abstract</div>
        </div>
        """
        
        mock_get.side_effect = [mock_response_429, mock_response_success]
        
        results = advanced_google_scholar_search("test query", num_results=1)
        # The retry mechanism should succeed on the second attempt for rate limiting
        assert len(results) == 1
        assert mock_get.call_count == 2


class TestPubMedSearch:
    """Test PubMed search functionality."""
    
    @patch('src.mcp_citation.citation.requests.get')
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
    
    @patch('src.mcp_citation.citation.requests.get')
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
    
    @patch('src.mcp_citation.citation.requests.get')
    def test_pubmed_search_http_error(self, mock_get):
        """Test PubMed search with HTTP error."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response
        
        results = pubmed_search("test query", 1)
        assert results == []
    
    def test_pubmed_search_invalid_query(self):
        """Test PubMed search with invalid query."""
        results = pubmed_search("", 1)
        assert results == []
        
        results = pubmed_search(None, 1)
        assert results == []
    
    @patch('src.mcp_citation.citation.requests.get')
    def test_pubmed_search_article_fetch_error(self, mock_get):
        """Test PubMed search with article fetch error."""
        # Search succeeds but article fetch fails
        search_response = Mock()
        search_response.status_code = 200
        search_response.json.return_value = {
            'esearchresult': {
                'idlist': ['12345']
            }
        }
        
        article_response = Mock()
        article_response.status_code = 500
        
        mock_get.side_effect = [search_response, article_response]
        
        results = pubmed_search("test query", 1)
        assert results == []


class TestAuthorInfo:
    """Test author information retrieval."""
    
    @patch('src.mcp_citation.citation.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.citation.scholarly')
    def test_get_author_info_success(self, mock_scholarly):
        """Test successful author info retrieval."""
        mock_author = Mock()
        mock_author.get.return_value = "Test Author"
        
        mock_filled_author = Mock()
        mock_filled_author.get.side_effect = lambda key, default=None: {
            'name': 'Test Author',
            'affiliation': 'Test University',
            'interests': ['AI', 'Machine Learning'],
            'citedby': 1000,
            'publications': [
                {
                    'bib': {'title': 'Paper 1', 'pub_year': '2023'},
                    'num_citations': 50
                }
            ]
        }.get(key, default)
        
        # Fix the mock to return an iterable
        mock_scholarly.search_author.return_value = iter([mock_author])
        mock_scholarly.fill.return_value = mock_filled_author
        
        result = get_author_info("Test Author")
        
        assert result['name'] == "Test Author"
        assert result['affiliation'] == "Test University"
        assert result['interests'] == ['AI', 'Machine Learning']
        assert result['citedby'] == 1000
        assert len(result['publications']) == 1
    
    @patch('src.mcp_citation.citation.SCHOLARLY_AVAILABLE', False)
    def test_get_author_info_library_unavailable(self):
        """Test author info when scholarly library is unavailable."""
        result = get_author_info("Test Author")
        assert "error" in result
        assert "scholarly library not available" in result['error']
    
    @patch('src.mcp_citation.citation.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.citation.scholarly')
    def test_get_author_info_exception(self, mock_scholarly):
        """Test author info retrieval with exception."""
        mock_scholarly.search_author.side_effect = Exception("API error")
        
        result = get_author_info("Test Author")
        assert "error" in result
        assert "API error" in result['error']


class TestCitationFormatting:
    """Test citation formatting functionality."""
    
    def test_format_citation_apa(self):
        """Test APA citation formatting."""
        article_data = {
            'title': 'Test Paper',
            'authors': 'John Doe',
            'year': '2023',
            'url': 'http://example.com'
        }
        
        citation = format_citation(article_data, 'apa')
        expected = "John Doe. (2023). Test Paper. Retrieved from http://example.com"
        assert citation == expected
    
    def test_format_citation_mla(self):
        """Test MLA citation formatting."""
        article_data = {
            'title': 'Test Paper',
            'authors': 'John Doe',
            'year': '2023',
            'url': 'http://example.com'
        }
        
        citation = format_citation(article_data, 'mla')
        expected = '"Test Paper." John Doe. Web. 2023. <http://example.com>.'
        assert citation == expected
    
    def test_format_citation_chicago(self):
        """Test Chicago citation formatting."""
        article_data = {
            'title': 'Test Paper',
            'authors': 'John Doe',
            'year': '2023'
        }
        
        citation = format_citation(article_data, 'chicago')
        expected = "John Doe. Test Paper"
        assert citation == expected
    
    def test_format_citation_no_url(self):
        """Test citation formatting without URL."""
        article_data = {
            'title': 'Test Paper',
            'authors': 'John Doe',
            'year': '2023'
        }
        
        citation = format_citation(article_data, 'apa')
        expected = "John Doe. (2023). Test Paper."
        assert citation == expected
    
    def test_format_citation_missing_year(self):
        """Test citation formatting with missing year."""
        article_data = {
            'title': 'Test Paper',
            'authors': 'John Doe',
            'url': 'http://example.com'
        }
        
        citation = format_citation(article_data, 'apa')
        expected = "John Doe. (n.d.). Test Paper. Retrieved from http://example.com"
        assert citation == expected


class TestBibliographyCreation:
    """Test bibliography creation functionality."""
    
    def test_create_bibliography_single_article(self):
        """Test bibliography creation with single article."""
        articles = [{
            'title': 'Test Paper',
            'authors': 'John Doe',
            'year': '2023'
        }]
        
        bibliography = create_bibliography(articles, 'apa')
        assert len(bibliography) == 1
        assert "John Doe. (2023). Test Paper." in bibliography[0]
    
    def test_create_bibliography_multiple_articles(self):
        """Test bibliography creation with multiple articles."""
        articles = [
            {
                'title': 'Paper 1',
                'authors': 'John Doe',
                'year': '2023'
            },
            {
                'title': 'Paper 2',
                'authors': 'Jane Smith',
                'year': '2022'
            }
        ]
        
        bibliography = create_bibliography(articles, 'mla')
        assert len(bibliography) == 2
        assert "Paper 1" in bibliography[0]
        assert "Paper 2" in bibliography[1]
    
    def test_create_bibliography_empty_list(self):
        """Test bibliography creation with empty article list."""
        bibliography = create_bibliography([], 'apa')
        assert bibliography == []
    
    def test_create_bibliography_different_styles(self):
        """Test bibliography creation with different citation styles."""
        articles = [{
            'title': 'Test Paper',
            'authors': 'John Doe',
            'year': '2023',
            'url': 'http://example.com'
        }]
        
        apa_bib = create_bibliography(articles, 'apa')
        mla_bib = create_bibliography(articles, 'mla')
        
        assert "Retrieved from" in apa_bib[0]  # APA includes URL
        assert "Web." in mla_bib[0]  # MLA includes Web


class TestErrorHandling:
    """Test error handling and edge cases."""
    
    def test_empty_query_handling(self):
        """Test handling of empty queries."""
        results = google_scholar_search("", 1)
        assert results == []
        
        results = advanced_google_scholar_search("", 1)
        assert results == []
        
        results = pubmed_search("", 1)
        assert results == []
    
    def test_none_query_handling(self):
        """Test handling of None queries."""
        results = google_scholar_search(None, 1)
        assert results == []
        
        results = advanced_google_scholar_search(None, 1)
        assert results == []
        
        results = pubmed_search(None, 1)
        assert results == []
    
    def test_invalid_num_results_handling(self):
        """Test handling of invalid number of results."""
        # These should be handled gracefully
        results = google_scholar_search("test", 0)
        assert results == []
        
        results = google_scholar_search("test", -1)
        assert results == []
    
    def test_malformed_data_handling(self):
        """Test handling of malformed citation data."""
        # Test with incomplete data
        incomplete_data = {'title': 'Test'}
        assert _validate_citation_data(incomplete_data) is False
        
        # Test with None data
        assert _validate_citation_data(None) is False
        
        # Test with empty dict
        assert _validate_citation_data({}) is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
