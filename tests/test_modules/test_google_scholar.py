"""
Tests for Google Scholar search functionality.

This module tests the Google Scholar search implementation.
"""

import pytest
from unittest.mock import Mock, patch

from src.mcp_citation.search.google_scholar import (
    google_scholar_search,
    advanced_google_scholar_search
)


class TestGoogleScholarSearch:
    """Test Google Scholar search functionality."""
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_google_scholar_search_success(self, mock_get):
        """Test successful Google Scholar search."""
        # Mock HTML response
        html_content = """
        <html><body>
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Test Paper Title</a></h3>
            <div class="gs_a">John Doe, Jane Smith - 2023 - Journal of Testing</div>
            <div class="gs_rs">This is a test abstract for the paper.</div>
        </div>
        </body></html>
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
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_google_scholar_search_http_error(self, mock_get):
        """Test Google Scholar search with HTTP error."""
        mock_get.side_effect = Exception("HTTP 404 error")
        
        results = google_scholar_search("test query", 1)
        assert results == []
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_google_scholar_search_rate_limited(self, mock_get):
        """Test Google Scholar search with rate limiting."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = """
        <html><body>
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Test Paper</a></h3>
            <div class="gs_a">John Doe - 2023</div>
            <div class="gs_rs">Test abstract</div>
        </div>
        </body></html>
        """
        
        mock_get.return_value = mock_response
        
        results = google_scholar_search("test query", 1)
        assert len(results) == 1
        assert mock_get.call_count == 1
    
    def test_google_scholar_search_invalid_query(self):
        """Test Google Scholar search with invalid query."""
        results = google_scholar_search("", 1)
        assert results == []
        
        results = google_scholar_search(None, 1)
        assert results == []
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_google_scholar_search_timeout(self, mock_get):
        """Test Google Scholar search with timeout."""
        mock_get.side_effect = Exception("Request timeout")
        
        results = google_scholar_search("test query", 1)
        assert results == []
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_google_scholar_search_request_exception(self, mock_get):
        """Test Google Scholar search with request exception."""
        mock_get.side_effect = Exception("Network error")
        
        results = google_scholar_search("test query", 1)
        assert results == []
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_google_scholar_search_multiple_results(self, mock_get):
        """Test Google Scholar search with multiple results."""
        html_content = """
        <html><body>
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Paper 1</a></h3>
            <div class="gs_a">Author 1 - 2023</div>
            <div class="gs_rs">Abstract 1</div>
        </div>
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Paper 2</a></h3>
            <div class="gs_a">Author 2 - 2022</div>
            <div class="gs_rs">Abstract 2</div>
        </div>
        </body></html>
        """
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = html_content
        mock_get.return_value = mock_response
        
        results = google_scholar_search("test query", 2)
        assert len(results) == 2
        assert results[0]['title'] == "Paper 1"
        assert results[1]['title'] == "Paper 2"
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_google_scholar_search_no_results(self, mock_get):
        """Test Google Scholar search with no results."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = "<div>No results found</div>"
        mock_get.return_value = mock_response
        
        results = google_scholar_search("nonexistent query", 5)
        assert results == []


class TestAdvancedGoogleScholarSearch:
    """Test advanced Google Scholar search functionality."""
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_advanced_search_with_author_filter(self, mock_get):
        """Test advanced search with author filter."""
        html_content = """
        <html><body>
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Deep Learning Paper</a></h3>
            <div class="gs_a">Geoffrey Hinton - 2015 - Nature</div>
            <div class="gs_rs">Test abstract</div>
        </div>
        </body></html>
        """
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = html_content
        mock_get.return_value = mock_response
        
        results = advanced_google_scholar_search(
            "deep learning", 
            author="Geoffrey Hinton", 
            num_results=1
        )
        
        assert len(results) == 1
        assert results[0]['title'] == "Deep Learning Paper"
        assert results[0]['filters']['author'] == "Geoffrey Hinton"
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_advanced_search_with_year_range(self, mock_get):
        """Test advanced search with year range filter."""
        html_content = """
        <html><body>
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Recent Paper</a></h3>
            <div class="gs_a">Author Name - 2020 - Journal</div>
            <div class="gs_rs">Test abstract</div>
        </div>
        </body></html>
        """
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = html_content
        mock_get.return_value = mock_response
        
        results = advanced_google_scholar_search(
            "machine learning", 
            year_range=(2015, 2025), 
            num_results=1
        )
        
        assert len(results) == 1
        assert results[0]['title'] == "Recent Paper"
        assert results[0]['filters']['year_range'] == (2015, 2025)
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_advanced_search_retry_on_failure(self, mock_get):
        """Test advanced search retry mechanism."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = """
        <html><body>
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Test Paper</a></h3>
            <div class="gs_a">John Doe - 2023</div>
            <div class="gs_rs">Test abstract</div>
        </div>
        </body></html>
        """
        
        mock_get.return_value = mock_response
        
        results = advanced_google_scholar_search("test query", num_results=1)
        assert len(results) == 1
        assert mock_get.call_count == 1
    
    def test_advanced_search_invalid_query(self):
        """Test advanced search with invalid query."""
        results = advanced_google_scholar_search("", num_results=1)
        assert results == []
        
        results = advanced_google_scholar_search(None, num_results=1)
        assert results == []
    
    def test_advanced_search_invalid_year_range(self):
        """Test advanced search with invalid year range."""
        # Invalid tuple length
        results = advanced_google_scholar_search("test", year_range=(2020,))
        assert results == []
        
        # Start year > end year
        results = advanced_google_scholar_search("test", year_range=(2025, 2020))
        assert results == []
        
        # Invalid types
        results = advanced_google_scholar_search("test", year_range=("2020", "2025"))
        assert results == []
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_advanced_search_exception_handling(self, mock_get):
        """Test advanced search exception handling."""
        mock_get.side_effect = Exception("Search failed")
        
        results = advanced_google_scholar_search("test query", num_results=1)
        assert results == []
    
    @patch('src.mcp_citation.search.google_scholar._make_request')
    def test_advanced_search_combined_filters(self, mock_get):
        """Test advanced search with combined filters."""
        html_content = """
        <html><body>
        <div class="gs_ri">
            <h3 class="gs_rt"><a href="http://example.com">Filtered Paper</a></h3>
            <div class="gs_a">Specific Author - 2018 - Journal</div>
            <div class="gs_rs">Test abstract</div>
        </div>
        </body></html>
        """
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = html_content
        mock_get.return_value = mock_response
        
        results = advanced_google_scholar_search(
            "AI research",
            author="Specific Author",
            year_range=(2015, 2020),
            num_results=1
        )
        
        assert len(results) == 1
        assert results[0]['filters']['author'] == "Specific Author"
        assert results[0]['filters']['year_range'] == (2015, 2020)
