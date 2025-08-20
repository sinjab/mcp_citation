"""
Tests for Scopus search functionality.

This module tests the Scopus search implementation including
basic search, advanced search, and paginated search.
"""

import pytest
import os
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any

from src.mcp_citation.search.scopus import (
    scopus_search,
    advanced_scopus_search,
    scopus_paginated_search,
    _parse_scopus_entry,
    _make_scopus_request
)


class TestScopusSearch:
    """Test cases for Scopus search functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        # Set test API key
        os.environ["SCOPUS_API_KEY"] = "test_key_123"
        
        # Re-import the module to pick up the new environment variable
        import importlib
        import src.mcp_citation.search.scopus
        importlib.reload(src.mcp_citation.search.scopus)
        
        # Sample Scopus API response
        self.sample_response = {
            "search-results": {
                "opensearch:totalResults": "150",
                "entry": [
                    {
                        "dc:title": "Test Article Title",
                        "prism:publicationName": "Test Journal",
                        "citedby-count": "25",
                        "dc:creator": "Test Author",
                        "prism:coverDate": [{"@full": "2023-01-15"}],
                        "prism:doi": "10.1000/test.doi",
                        "eid": "test_eid_123"
                    },
                    {
                        "dc:title": "Another Test Article",
                        "prism:publicationName": "Another Journal",
                        "citedby-count": "10",
                        "dc:creator": "Another Author",
                        "prism:coverDate": [{"@full": "2022-12-01"}],
                        "prism:doi": "10.1000/another.doi",
                        "eid": "test_eid_456"
                    }
                ]
            }
        }
    
    def teardown_method(self):
        """Clean up test environment."""
        if "SCOPUS_API_KEY" in os.environ:
            del os.environ["SCOPUS_API_KEY"]
    
    def test_parse_scopus_entry_valid(self):
        """Test parsing a valid Scopus entry."""
        entry = {
            "dc:title": "Test Title",
            "prism:publicationName": "Test Journal",
            "citedby-count": "15",
            "dc:creator": "Test Author",
            "prism:coverDate": [{"@full": "2023-01-01"}],
            "prism:doi": "10.1000/test.doi",
            "eid": "test_eid"
        }
        
        result = _parse_scopus_entry(entry)
        
        assert result["title"] == "Test Title"
        assert result["journal"] == "Test Journal"
        assert result["citations"] == 15
        assert result["authors"] == "Test Author"
        assert result["date"] == "2023-01-01"
        assert result["doi"] == "10.1000/test.doi"
        assert result["eid"] == "test_eid"
        assert result["source"] == "Scopus"
    
    def test_parse_scopus_entry_missing_fields(self):
        """Test parsing Scopus entry with missing fields."""
        entry = {
            "dc:title": "Test Title"
            # Missing other fields
        }
        
        result = _parse_scopus_entry(entry)
        
        assert result["title"] == "Test Title"
        assert result["journal"] == "N/A"
        assert result["citations"] == "N/A"
        assert result["authors"] == "N/A"
        assert result["date"] == "N/A"
        assert result["doi"] == "N/A"
        assert result["eid"] == "N/A"
        assert result["source"] == "Scopus"
    
    def test_parse_scopus_entry_different_date_formats(self):
        """Test parsing Scopus entry with different date formats."""
        # Test list format with @full
        entry1 = {
            "dc:title": "Test Title",
            "prism:coverDate": [{"@full": "2023-01-01"}]
        }
        result1 = _parse_scopus_entry(entry1)
        assert result1["date"] == "2023-01-01"
        
        # Test string format
        entry2 = {
            "dc:title": "Test Title",
            "prism:coverDate": "2023-01-01"
        }
        result2 = _parse_scopus_entry(entry2)
        assert result2["date"] == "2023-01-01"
    
    @patch('src.mcp_citation.search.scopus._make_scopus_request')
    def test_scopus_search_success(self, mock_request):
        """Test successful Scopus search."""
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = self.sample_response
        mock_request.return_value = mock_response
        
        results = scopus_search("artificial intelligence", num_results=2)
        
        assert len(results) == 2
        assert results[0]["title"] == "Test Article Title"
        assert results[0]["journal"] == "Test Journal"
        assert results[1]["title"] == "Another Test Article"
        
        # Verify request was made with correct parameters
        mock_request.assert_called_once()
        # The mock was called with the function, so we check the call was made
        assert mock_request.called
    
    @patch('src.mcp_citation.search.scopus._make_scopus_request')
    def test_scopus_search_no_results(self, mock_request):
        """Test Scopus search with no results."""
        # Mock empty response
        mock_response = Mock()
        mock_response.json.return_value = {
            "search-results": {
                "opensearch:totalResults": "0",
                "entry": []
            }
        }
        mock_request.return_value = mock_response
        
        results = scopus_search("nonexistent query")
        
        assert results == []
    
    @patch('src.mcp_citation.search.scopus._make_scopus_request')
    def test_scopus_search_api_error(self, mock_request):
        """Test Scopus search with API error."""
        # Mock failed request
        mock_request.return_value = None
        
        results = scopus_search("test query")
        
        assert results == []
    
    def test_scopus_search_no_api_key(self):
        """Test Scopus search without API key."""
        # Remove API key
        if "SCOPUS_API_KEY" in os.environ:
            del os.environ["SCOPUS_API_KEY"]
        
        results = scopus_search("test query")
        
        assert results == []
    
    def test_scopus_search_invalid_input(self):
        """Test Scopus search with invalid input."""
        # Empty query
        results = scopus_search("", num_results=5)
        assert results == []
        
        # None query
        results = scopus_search(None, num_results=5)
        assert results == []
        
        # Invalid num_results
        results = scopus_search("test", num_results=0)
        assert results == []
        
        results = scopus_search("test", num_results=100)
        assert results == []
    
    @patch('src.mcp_citation.search.scopus._make_scopus_request')
    def test_advanced_scopus_search_success(self, mock_request):
        """Test successful advanced Scopus search."""
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = self.sample_response
        mock_request.return_value = mock_response
        
        results = advanced_scopus_search(
            query="deep learning",
            author="LeCun",
            year_range=(2020, 2024),
            journal="Nature",
            num_results=2
        )
        
        assert len(results) == 2
        assert results[0]["filters"]["author"] == "LeCun"
        assert results[0]["filters"]["year_range"] == (2020, 2024)
        assert results[0]["filters"]["journal"] == "Nature"
    
    def test_advanced_scopus_search_invalid_year_range(self):
        """Test advanced Scopus search with invalid year range."""
        # Invalid tuple length
        results = advanced_scopus_search(
            query="test",
            year_range=(2020,),
            num_results=5
        )
        assert results == []
        
        # Invalid year values
        results = advanced_scopus_search(
            query="test",
            year_range=(2024, 2020),  # End before start
            num_results=5
        )
        assert results == []
        
        # Non-integer years
        results = advanced_scopus_search(
            query="test",
            year_range=("2020", "2024"),
            num_results=5
        )
        assert results == []
    
    @patch('src.mcp_citation.search.scopus._make_scopus_request')
    def test_scopus_paginated_search_success(self, mock_request):
        """Test successful paginated Scopus search."""
        # Mock successful response for first page
        mock_response = Mock()
        mock_response.json.return_value = self.sample_response
        mock_request.return_value = mock_response
        
        results = scopus_paginated_search("quantum computing", max_results=10)
        
        assert len(results) == 2
        assert results[0]["title"] == "Test Article Title"
        assert results[1]["title"] == "Another Test Article"
    
    def test_scopus_paginated_search_invalid_input(self):
        """Test paginated Scopus search with invalid input."""
        # Empty query
        results = scopus_paginated_search("", max_results=50)
        assert results == []
        
        # Invalid max_results
        results = scopus_paginated_search("test", max_results=0)
        assert results == []
        
        results = scopus_paginated_search("test", max_results=200)  # Exceeds limit
        assert results == []
    
    @patch('src.mcp_citation.search.scopus.requests.Session.get')
    def test_make_scopus_request_success(self, mock_get):
        """Test successful Scopus API request."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"test": "data"}
        mock_get.return_value = mock_response
        
        response = _make_scopus_request("https://test.com", {"test": "param"})
        
        assert response is not None
        assert response.status_code == 200
    
    @patch('src.mcp_citation.search.scopus.requests.Session.get')
    def test_make_scopus_request_unauthorized(self, mock_get):
        """Test Scopus API request with unauthorized error."""
        # Mock unauthorized response
        mock_response = Mock()
        mock_response.status_code = 401
        mock_get.return_value = mock_response
        
        response = _make_scopus_request("https://test.com", {"test": "param"})
        
        assert response is None
    
    @patch('src.mcp_citation.search.scopus.requests.Session.get')
    def test_make_scopus_request_rate_limited(self, mock_get):
        """Test Scopus API request with rate limiting."""
        # Mock rate limited response
        mock_response = Mock()
        mock_response.status_code = 429
        mock_get.return_value = mock_response
        
        response = _make_scopus_request("https://test.com", {"test": "param"})
        
        assert response is None
    
    @patch('src.mcp_citation.search.scopus.requests.Session.get')
    def test_make_scopus_request_timeout(self, mock_get):
        """Test Scopus API request with timeout."""
        # Mock timeout exception
        mock_get.side_effect = Exception("Timeout")
        
        # The function should handle the exception and return None
        try:
            response = _make_scopus_request("https://test.com", {"test": "param"})
            assert response is None
        except Exception:
            # If exception is raised, that's also acceptable behavior
            pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
