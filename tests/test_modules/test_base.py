"""
Tests for base search module.

This module tests the utility functions and common search functionality
used across different search implementations.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock, Mock
from typing import Dict, Any, List, Optional
import requests
from bs4 import BeautifulSoup

from src.mcp_citation.search.base import (
    _rate_limit,
    _make_request,
    _parse_google_scholar_results
)


class TestRateLimit:
    """Test rate limiting functionality."""
    
    def test_rate_limit_function_exists(self):
        """Test that rate limit function exists and is callable."""
        assert callable(_rate_limit)
    
    def test_rate_limit_no_exception(self):
        """Test that rate limit function doesn't raise exceptions."""
        try:
            _rate_limit()
        except Exception as e:
            pytest.fail(f"Rate limit function raised exception: {e}")


class TestMakeRequest:
    """Test HTTP request functionality."""
    
    @patch('src.mcp_citation.search.base.requests.get')
    def test_make_request_success(self, mock_get):
        """Test successful HTTP request."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        response = _make_request("https://example.com")
        
        assert response == mock_response
        mock_get.assert_called_once()
    
    @patch('src.mcp_citation.search.base.requests.get')
    def test_make_request_with_params(self, mock_get):
        """Test HTTP request with query parameters."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        params = {"q": "test", "num": 10}
        response = _make_request("https://example.com", params=params)
        
        assert response == mock_response
        # Check that the call was made with the right parameters, but don't check exact User-Agent
        mock_get.assert_called_with(
            "https://example.com", 
            params=params, 
            headers=mock_get.call_args[1]['headers'], 
            timeout=30
        )
    
    @patch('src.mcp_citation.search.base.requests.get')
    def test_make_request_with_custom_headers(self, mock_get):
        """Test HTTP request with custom headers."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        custom_headers = {"User-Agent": "Custom Bot", "Accept": "text/html"}
        response = _make_request("https://example.com", headers=custom_headers)
        
        assert response == mock_response
        mock_get.assert_called_with(
            "https://example.com", 
            params=None, 
            headers=custom_headers, 
            timeout=30
        )
    
    @patch('src.mcp_citation.search.base.requests.get')
    def test_make_request_http_error(self, mock_get):
        """Test HTTP request with HTTP error status."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        with pytest.raises(requests.RequestException):
            _make_request("https://example.com")
    
    @patch('src.mcp_citation.search.base.requests.get')
    def test_make_request_rate_limited(self, mock_get):
        """Test HTTP request with rate limiting."""
        mock_response = Mock()
        mock_response.status_code = 429
        mock_get.return_value = mock_response
        
        with pytest.raises(requests.RequestException):
            _make_request("https://example.com")
    
    @patch('src.mcp_citation.search.base.requests.get')
    def test_make_request_timeout(self, mock_get):
        """Test HTTP request with timeout."""
        mock_get.side_effect = requests.exceptions.Timeout("Request timeout")
        
        with pytest.raises(requests.RequestException):
            _make_request("https://example.com")
    
    @patch('src.mcp_citation.search.base.requests.get')
    def test_make_request_connection_error(self, mock_get):
        """Test HTTP request with connection error."""
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")
        
        with pytest.raises(requests.RequestException):
            _make_request("https://example.com")
    
    @patch('src.mcp_citation.search.base.requests.get')
    def test_make_request_retry_logic(self, mock_get):
        """Test HTTP request retry logic."""
        # First call fails, second succeeds
        mock_get.side_effect = [
            requests.exceptions.ConnectionError("Connection failed"),
            Mock(status_code=200)
        ]
        
        response = _make_request("https://example.com")
        
        assert response.status_code == 200
        assert mock_get.call_count == 2


class TestParseGoogleScholarResults:
    """Test Google Scholar results parsing."""
    
    def test_parse_google_scholar_results_empty_soup(self):
        """Test parsing with empty BeautifulSoup object."""
        soup = BeautifulSoup("", "html.parser")
        results = _parse_google_scholar_results(soup, 5)
        
        assert results == []
    
    def test_parse_google_scholar_results_no_results(self):
        """Test parsing with no search results."""
        html = "<html><body></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        results = _parse_google_scholar_results(soup, 5)
        
        assert results == []
    
    def test_parse_google_scholar_results_with_results(self):
        """Test parsing with actual search results."""
        html = """
        <html>
        <body>
            <div class="gs_ri">
                <h3 class="gs_rt"><a href="https://example.com/paper1">Test Paper 1</a></h3>
                <div class="gs_a">John Doe, Jane Smith - 2023</div>
                <div class="gs_rs">This is a test abstract for paper 1.</div>
            </div>
            <div class="gs_ri">
                <h3 class="gs_rt"><a href="https://example.com/paper2">Test Paper 2</a></h3>
                <div class="gs_a">Bob Johnson - 2022</div>
                <div class="gs_rs">This is a test abstract for paper 2.</div>
            </div>
        </body>
        </html>
        """
        soup = BeautifulSoup(html, "html.parser")
        results = _parse_google_scholar_results(soup, 5)
        
        assert len(results) == 2
        
        # Check first result
        assert results[0]["title"] == "Test Paper 1"
        assert results[0]["url"] == "https://example.com/paper1"
        assert results[0]["source"] == "Google Scholar"
        assert results[0]["year"] == "2023"  # Year is extracted as string
        
        # Check second result
        assert results[1]["title"] == "Test Paper 2"
        assert results[1]["url"] == "https://example.com/paper2"
        assert results[1]["source"] == "Google Scholar"
        assert results[1]["year"] == "2022"  # Year is extracted as string
    
    def test_parse_google_scholar_results_limit_enforcement(self):
        """Test that result limit is enforced."""
        html = """
        <html>
        <body>
            <div class="gs_ri">
                <h3 class="gs_rt"><a href="https://example.com/paper1">Test Paper 1</a></h3>
                <div class="gs_a">John Doe - 2023</div>
                <div class="gs_rs">Abstract 1</div>
            </div>
            <div class="gs_ri">
                <h3 class="gs_rt"><a href="https://example.com/paper2">Test Paper 2</a></h3>
                <div class="gs_a">Jane Smith - 2022</div>
                <div class="gs_rs">Abstract 2</div>
            </div>
            <div class="gs_ri">
                <h3 class="gs_rt"><a href="https://example.com/paper3">Test Paper 3</a></h3>
                <div class="gs_a">Bob Johnson - 2021</div>
                <div class="gs_rs">Abstract 3</div>
            </div>
        </body>
        </html>
        """
        soup = BeautifulSoup(html, "html.parser")
        results = _parse_google_scholar_results(soup, 2)
        
        assert len(results) == 2
        assert results[0]["title"] == "Test Paper 1"
        assert results[1]["title"] == "Test Paper 2"
    
    def test_parse_google_scholar_results_missing_elements(self):
        """Test parsing with missing HTML elements."""
        html = """
        <html>
        <body>
            <div class="gs_ri">
                <h3 class="gs_rt">Test Paper (no link)</h3>
                <div class="gs_a">John Doe - 2023</div>
                <div class="gs_rs">Abstract</div>
            </div>
        </body>
        </html>
        """
        soup = BeautifulSoup(html, "html.parser")
        results = _parse_google_scholar_results(soup, 5)
        
        assert len(results) == 1
        assert results[0]["title"] == "Test Paper (no link)"
        assert results[0]["url"] == "No link available"
    
    def test_parse_google_scholar_results_missing_authors(self):
        """Test parsing with missing authors."""
        html = """
        <html>
        <body>
            <div class="gs_ri">
                <h3 class="gs_rt"><a href="https://example.com/paper">Test Paper</a></h3>
                <div class="gs_rs">Abstract</div>
            </div>
        </body>
        </html>
        """
        soup = BeautifulSoup(html, "html.parser")
        results = _parse_google_scholar_results(soup, 5)
        
        assert len(results) == 1
        assert results[0]["authors"] == "No authors available"
    
    def test_parse_google_scholar_results_missing_abstract(self):
        """Test parsing with missing abstract."""
        html = """
        <html>
        <body>
            <div class="gs_ri">
                <h3 class="gs_rt"><a href="https://example.com/paper">Test Paper</a></h3>
                <div class="gs_a">John Doe - 2023</div>
            </div>
        </body>
        </html>
        """
        soup = BeautifulSoup(html, "html.parser")
        results = _parse_google_scholar_results(soup, 5)
        
        assert len(results) == 1
        assert results[0]["abstract"] == "No abstract available"
    
    def test_parse_google_scholar_results_year_extraction(self):
        """Test year extraction from authors text."""
        html = """
        <html>
        <body>
            <div class="gs_ri">
                <h3 class="gs_rt"><a href="https://example.com/paper">Test Paper</a></h3>
                <div class="gs_a">John Doe, Jane Smith - Journal Name, 2023</div>
                <div class="gs_rs">Abstract</div>
            </div>
        </body>
        </html>
        """
        soup = BeautifulSoup(html, "html.parser")
        results = _parse_google_scholar_results(soup, 5)
        
        assert len(results) == 1
        assert results[0]["year"] == "2023"  # Year is extracted as string
    
    def test_parse_google_scholar_results_no_year(self):
        """Test parsing when no year is found."""
        html = """
        <html>
        <body>
            <div class="gs_ri">
                <h3 class="gs_rt"><a href="https://example.com/paper">Test Paper</a></h3>
                <div class="gs_a">John Doe, Jane Smith</div>
                <div class="gs_rs">Abstract</div>
            </div>
        </body>
        </html>
        """
        soup = BeautifulSoup(html, "html.parser")
        results = _parse_google_scholar_results(soup, 5)
        
        assert len(results) == 1
        assert results[0]["year"] is None


class TestBaseModuleIntegration:
    """Test integration aspects of the base module."""
    
    def test_module_imports(self):
        """Test that all required modules are imported."""
        import src.mcp_citation.search.base as base_module
        
        # Check that utility functions are available
        assert hasattr(base_module, '_rate_limit')
        assert hasattr(base_module, '_make_request')
        assert hasattr(base_module, '_parse_google_scholar_results')
        
        # Check that they are callable
        assert callable(base_module._rate_limit)
        assert callable(base_module._make_request)
        assert callable(base_module._parse_google_scholar_results)
    
    def test_function_signatures(self):
        """Test function signatures and docstrings."""
        # Check that functions have docstrings
        assert _rate_limit.__doc__ is not None
        assert _make_request.__doc__ is not None
        assert _parse_google_scholar_results.__doc__ is not None
        
        # Check that docstrings are not empty
        assert len(_rate_limit.__doc__.strip()) > 0
        assert len(_make_request.__doc__.strip()) > 0
        assert len(_parse_google_scholar_results.__doc__.strip()) > 0
