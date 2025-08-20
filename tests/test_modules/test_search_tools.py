"""
Tests for search tools module.

This module tests the MCP tool implementations for searching
academic sources and retrieving citation data.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from typing import Dict, Any, List, Optional, Tuple

from src.mcp_citation.tools.search_tools import (
    search_google_scholar,
    advanced_scholar_search,
    search_pubmed,
    search_multiple_sources
)


class TestSearchGoogleScholar:
    """Test search_google_scholar function."""
    
    @pytest.mark.asyncio
    async def test_search_google_scholar_success(self):
        """Test successful Google Scholar search."""
        mock_ctx = AsyncMock()
        mock_results = [
            {"title": "Paper 1", "authors": ["John Doe"], "year": 2023},
            {"title": "Paper 2", "authors": ["Jane Smith"], "year": 2022}
        ]
        
        with patch('src.mcp_citation.tools.search_tools.google_scholar_search', return_value=mock_results):
            result = await search_google_scholar("machine learning", 2, mock_ctx)
            
        assert result == mock_results
        # Check that both info calls were made (order may vary)
        mock_ctx.info.assert_any_call("Searching Google Scholar for: machine learning")
        mock_ctx.info.assert_any_call("Found 2 results from Google Scholar")
    
    @pytest.mark.asyncio
    async def test_search_google_scholar_empty_query(self):
        """Test Google Scholar search with empty query."""
        mock_ctx = AsyncMock()
        
        result = await search_google_scholar("", 5, mock_ctx)
        
        assert result == [{"error": "Empty or invalid search query"}]
        mock_ctx.error.assert_called_with("Empty or invalid search query")
    
    @pytest.mark.asyncio
    async def test_search_google_scholar_whitespace_query(self):
        """Test Google Scholar search with whitespace-only query."""
        mock_ctx = AsyncMock()
        
        result = await search_google_scholar("   ", 5, mock_ctx)
        
        assert result == [{"error": "Empty or invalid search query"}]
        mock_ctx.error.assert_called_with("Empty or invalid search query")
    
    @pytest.mark.asyncio
    async def test_search_google_scholar_none_query(self):
        """Test Google Scholar search with None query."""
        mock_ctx = AsyncMock()
        
        result = await search_google_scholar(None, 5, mock_ctx)
        
        assert result == [{"error": "Empty or invalid search query"}]
        mock_ctx.error.assert_called_with("Empty or invalid search query")
    
    @pytest.mark.asyncio
    async def test_search_google_scholar_invalid_num_results_low(self):
        """Test Google Scholar search with invalid low num_results."""
        mock_ctx = AsyncMock()
        
        result = await search_google_scholar("test", 0, mock_ctx)
        
        assert result == [{"error": "Invalid number of results. Must be between 1 and 20"}]
        mock_ctx.error.assert_called_with("Invalid number of results. Must be between 1 and 20")
    
    @pytest.mark.asyncio
    async def test_search_google_scholar_invalid_num_results_high(self):
        """Test Google Scholar search with invalid high num_results."""
        mock_ctx = AsyncMock()
        
        result = await search_google_scholar("test", 25, mock_ctx)
        
        assert result == [{"error": "Invalid number of results. Must be between 1 and 20"}]
        mock_ctx.error.assert_called_with("Invalid number of results. Must be between 1 and 20")
    
    @pytest.mark.asyncio
    async def test_search_google_scholar_no_results(self):
        """Test Google Scholar search with no results."""
        mock_ctx = AsyncMock()
        
        with patch('src.mcp_citation.tools.search_tools.google_scholar_search', return_value=[]):
            result = await search_google_scholar("nonexistent", 5, mock_ctx)
            
        assert result == []
        mock_ctx.info.assert_called_with("No results found")
    
    @pytest.mark.asyncio
    async def test_search_google_scholar_exception(self):
        """Test Google Scholar search when exception occurs."""
        mock_ctx = AsyncMock()
        
        with patch('src.mcp_citation.tools.search_tools.google_scholar_search', side_effect=Exception("Network error")):
            result = await search_google_scholar("test", 5, mock_ctx)
            
        assert result == [{"error": "Search failed: Network error"}]
        mock_ctx.error.assert_called_with("Google Scholar search failed: Network error")
    
    @pytest.mark.asyncio
    async def test_search_google_scholar_no_context(self):
        """Test Google Scholar search without context."""
        mock_results = [{"title": "Paper 1", "authors": ["John Doe"]}]
        
        with patch('src.mcp_citation.tools.search_tools.google_scholar_search', return_value=mock_results):
            result = await search_google_scholar("test", 5, None)
            
        assert result == mock_results


class TestAdvancedScholarSearch:
    """Test advanced_scholar_search function."""
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_success(self):
        """Test successful advanced Google Scholar search."""
        mock_ctx = AsyncMock()
        mock_results = [
            {"title": "Paper 1", "authors": ["John Doe"], "year": 2023}
        ]
        
        with patch('src.mcp_citation.tools.search_tools.advanced_google_scholar_search', return_value=mock_results):
            result = await advanced_scholar_search("machine learning", "John Doe", (2020, 2023), 1, mock_ctx)
            
        assert result == mock_results
        # Check that both info calls were made (order may vary)
        mock_ctx.info.assert_any_call("Advanced search: machine learning, author: John Doe, years: (2020, 2023)")
        mock_ctx.info.assert_any_call("Found 1 results from advanced search")
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_empty_query(self):
        """Test advanced search with empty query."""
        mock_ctx = AsyncMock()
        
        result = await advanced_scholar_search("", "John Doe", (2020, 2023), 5, mock_ctx)
        
        assert result == [{"error": "Empty or invalid search query"}]
        mock_ctx.error.assert_called_with("Empty or invalid search query")
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_invalid_num_results(self):
        """Test advanced search with invalid num_results."""
        mock_ctx = AsyncMock()
        
        result = await advanced_scholar_search("test", "John Doe", (2020, 2023), 25, mock_ctx)
        
        assert result == [{"error": "Invalid number of results. Must be between 1 and 20"}]
        mock_ctx.error.assert_called_with("Invalid number of results. Must be between 1 and 20")
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_invalid_year_range_format(self):
        """Test advanced search with invalid year range format."""
        mock_ctx = AsyncMock()
        
        result = await advanced_scholar_search("test", "John Doe", "2020-2023", 5, mock_ctx)
        
        assert result == [{"error": "Invalid year range format. Expected tuple (start_year, end_year)"}]
        mock_ctx.error.assert_called_with("Invalid year range format. Expected tuple (start_year, end_year)")
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_invalid_year_range_length(self):
        """Test advanced search with invalid year range length."""
        mock_ctx = AsyncMock()
        
        result = await advanced_scholar_search("test", "John Doe", (2020,), 5, mock_ctx)
        
        assert result == [{"error": "Invalid year range format. Expected tuple (start_year, end_year)"}]
        mock_ctx.error.assert_called_with("Invalid year range format. Expected tuple (start_year, end_year)")
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_invalid_year_range_types(self):
        """Test advanced search with invalid year range types."""
        mock_ctx = AsyncMock()
        
        result = await advanced_scholar_search("test", "John Doe", ("2020", 2023), 5, mock_ctx)
        
        assert result == [{"error": "Invalid year range values"}]
        mock_ctx.error.assert_called_with("Invalid year range values")
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_invalid_year_range_order(self):
        """Test advanced search with invalid year range order."""
        mock_ctx = AsyncMock()
        
        result = await advanced_scholar_search("test", "John Doe", (2023, 2020), 5, mock_ctx)
        
        assert result == [{"error": "Invalid year range values"}]
        mock_ctx.error.assert_called_with("Invalid year range values")
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_no_results(self):
        """Test advanced search with no results."""
        mock_ctx = AsyncMock()
        
        with patch('src.mcp_citation.tools.search_tools.advanced_google_scholar_search', return_value=[]):
            result = await advanced_scholar_search("test", "John Doe", (2020, 2023), 5, mock_ctx)
            
        assert result == []
        mock_ctx.info.assert_called_with("No results found")
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_exception(self):
        """Test advanced search when exception occurs."""
        mock_ctx = AsyncMock()
        
        with patch('src.mcp_citation.tools.search_tools.advanced_google_scholar_search', side_effect=Exception("Search error")):
            result = await advanced_scholar_search("test", "John Doe", (2020, 2023), 5, mock_ctx)
            
        assert result == [{"error": "Advanced search failed: Search error"}]
        mock_ctx.error.assert_called_with("Advanced search failed: Search error")
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_no_year_range(self):
        """Test advanced search without year range."""
        mock_ctx = AsyncMock()
        mock_results = [{"title": "Paper 1", "authors": ["John Doe"]}]
        
        with patch('src.mcp_citation.tools.search_tools.advanced_google_scholar_search', return_value=mock_results):
            result = await advanced_scholar_search("test", "John Doe", None, 5, mock_ctx)
            
        assert result == mock_results
        mock_ctx.info.assert_any_call("Advanced search: test, author: John Doe, years: None")
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_no_context(self):
        """Test advanced search without context."""
        mock_results = [{"title": "Paper 1", "authors": ["John Doe"]}]
        
        with patch('src.mcp_citation.tools.search_tools.advanced_google_scholar_search', return_value=mock_results):
            result = await advanced_scholar_search("test", "John Doe", (2020, 2023), 5, None)
            
        assert result == mock_results


class TestSearchPubMed:
    """Test search_pubmed function."""
    
    @pytest.mark.asyncio
    async def test_search_pubmed_success(self):
        """Test successful PubMed search."""
        mock_ctx = AsyncMock()
        mock_results = [
            {"title": "Study 1", "authors": ["Dr. Smith"], "year": 2023},
            {"title": "Study 2", "authors": ["Dr. Johnson"], "year": 2022}
        ]
        
        with patch('src.mcp_citation.tools.search_tools.pubmed_search', return_value=mock_results):
            result = await search_pubmed("cancer research", 2, mock_ctx)
            
        assert result == mock_results
        # Check that both info calls were made (order may vary)
        mock_ctx.info.assert_any_call("Searching PubMed for: cancer research")
        mock_ctx.info.assert_any_call("Found 2 results from PubMed")
    
    @pytest.mark.asyncio
    async def test_search_pubmed_empty_query(self):
        """Test PubMed search with empty query."""
        mock_ctx = AsyncMock()
        
        result = await search_pubmed("", 5, mock_ctx)
        
        assert result == [{"error": "Empty or invalid search query"}]
        mock_ctx.error.assert_called_with("Empty or invalid search query")
    
    @pytest.mark.asyncio
    async def test_search_pubmed_invalid_num_results(self):
        """Test PubMed search with invalid num_results."""
        mock_ctx = AsyncMock()
        
        result = await search_pubmed("test", 25, mock_ctx)
        
        assert result == [{"error": "Invalid number of results. Must be between 1 and 20"}]
        mock_ctx.error.assert_called_with("Invalid number of results. Must be between 1 and 20")
    
    @pytest.mark.asyncio
    async def test_search_pubmed_no_results(self):
        """Test PubMed search with no results."""
        mock_ctx = AsyncMock()
        
        with patch('src.mcp_citation.tools.search_tools.pubmed_search', return_value=[]):
            result = await search_pubmed("nonexistent", 5, mock_ctx)
            
        assert result == []
        mock_ctx.info.assert_called_with("No results found")
    
    @pytest.mark.asyncio
    async def test_search_pubmed_exception(self):
        """Test PubMed search when exception occurs."""
        mock_ctx = AsyncMock()
        
        with patch('src.mcp_citation.tools.search_tools.pubmed_search', side_effect=Exception("Database error")):
            result = await search_pubmed("test", 5, mock_ctx)
            
        assert result == [{"error": "PubMed search failed: Database error"}]
        mock_ctx.error.assert_called_with("PubMed search failed: Database error")
    
    @pytest.mark.asyncio
    async def test_search_pubmed_no_context(self):
        """Test PubMed search without context."""
        mock_results = [{"title": "Study 1", "authors": ["Dr. Smith"]}]
        
        with patch('src.mcp_citation.tools.search_tools.pubmed_search', return_value=mock_results):
            result = await search_pubmed("test", 5, None)
            
        assert result == mock_results


class TestSearchMultipleSources:
    """Test search_multiple_sources function."""
    
    @pytest.mark.asyncio
    async def test_search_multiple_sources_success(self):
        """Test successful multi-source search."""
        mock_ctx = AsyncMock()
        mock_gs_results = [{"title": "GS Paper", "authors": ["John Doe"]}]
        mock_pubmed_results = [{"title": "PM Study", "authors": ["Dr. Smith"]}]
        
        with patch('src.mcp_citation.tools.search_tools.google_scholar_search', return_value=mock_gs_results), \
             patch('src.mcp_citation.tools.search_tools.pubmed_search', return_value=mock_pubmed_results):
            result = await search_multiple_sources("test", ["google_scholar", "pubmed"], 5, mock_ctx)
            
        expected = {
            "google_scholar": mock_gs_results,
            "pubmed": mock_pubmed_results
        }
        assert result == expected
        # Check that info calls were made (order may vary)
        mock_ctx.info.assert_any_call("Searching multiple sources for: test")
        mock_ctx.info.assert_any_call("Found 1 results from google_scholar")
        mock_ctx.info.assert_any_call("Found 1 results from pubmed")
    
    @pytest.mark.asyncio
    async def test_search_multiple_sources_default_sources(self):
        """Test multi-source search with default sources."""
        mock_ctx = AsyncMock()
        mock_gs_results = [{"title": "GS Paper", "authors": ["John Doe"]}]
        mock_pubmed_results = [{"title": "PM Study", "authors": ["Dr. Smith"]}]
        
        with patch('src.mcp_citation.tools.search_tools.google_scholar_search', return_value=mock_gs_results), \
             patch('src.mcp_citation.tools.search_tools.pubmed_search', return_value=mock_pubmed_results):
            result = await search_multiple_sources("test", None, 5, mock_ctx)
            
        expected = {
            "google_scholar": mock_gs_results,
            "pubmed": mock_pubmed_results,
            "scopus": []
        }
        assert result == expected
    
    @pytest.mark.asyncio
    async def test_search_multiple_sources_empty_query(self):
        """Test multi-source search with empty query."""
        mock_ctx = AsyncMock()
        
        result = await search_multiple_sources("", ["google_scholar"], 5, mock_ctx)
        
        assert result == {"error": "Empty or invalid search query"}
        mock_ctx.error.assert_called_with("Empty or invalid search query")
    
    @pytest.mark.asyncio
    async def test_search_multiple_sources_invalid_num_results(self):
        """Test multi-source search with invalid num_results."""
        mock_ctx = AsyncMock()
        
        result = await search_multiple_sources("test", ["google_scholar"], 25, mock_ctx)
        
        assert result == {"error": "Invalid number of results. Must be between 1 and 20"}
        mock_ctx.error.assert_called_with("Invalid number of results. Must be between 1 and 20")
    
    @pytest.mark.asyncio
    async def test_search_multiple_sources_unsupported_source(self):
        """Test multi-source search with unsupported source."""
        mock_ctx = AsyncMock()
        
        result = await search_multiple_sources("test", ["invalid_source"], 5, mock_ctx)
        
        assert result == {"error": "Unsupported source: invalid_source"}
        mock_ctx.error.assert_called_with("Unsupported source: invalid_source")
    
    @pytest.mark.asyncio
    async def test_search_multiple_sources_google_scholar_failure(self):
        """Test multi-source search when Google Scholar fails."""
        mock_ctx = AsyncMock()
        mock_pubmed_results = [{"title": "PM Study", "authors": ["Dr. Smith"]}]
        
        with patch('src.mcp_citation.tools.search_tools.google_scholar_search', side_effect=Exception("GS error")), \
             patch('src.mcp_citation.tools.search_tools.pubmed_search', return_value=mock_pubmed_results):
            result = await search_multiple_sources("test", ["google_scholar", "pubmed"], 5, mock_ctx)
            
        expected = {
            "google_scholar": [{"error": "Search failed: GS error"}],
            "pubmed": mock_pubmed_results
        }
        assert result == expected
        mock_ctx.error.assert_called_with("Search failed for google_scholar: GS error")
    
    @pytest.mark.asyncio
    async def test_search_multiple_sources_pubmed_failure(self):
        """Test multi-source search when PubMed fails."""
        mock_ctx = AsyncMock()
        mock_gs_results = [{"title": "GS Paper", "authors": ["John Doe"]}]
        
        with patch('src.mcp_citation.tools.search_tools.google_scholar_search', return_value=mock_gs_results), \
             patch('src.mcp_citation.tools.search_tools.pubmed_search', side_effect=Exception("PM error")):
            result = await search_multiple_sources("test", ["google_scholar", "pubmed"], 5, mock_ctx)
            
        expected = {
            "google_scholar": mock_gs_results,
            "pubmed": [{"error": "Search failed: PM error"}]
        }
        assert result == expected
        mock_ctx.error.assert_called_with("Search failed for pubmed: PM error")
    
    @pytest.mark.asyncio
    async def test_search_multiple_sources_exception(self):
        """Test multi-source search when exception occurs."""
        mock_ctx = AsyncMock()
        
        with patch('src.mcp_citation.tools.search_tools.google_scholar_search', side_effect=Exception("General error")):
            result = await search_multiple_sources("test", ["google_scholar"], 5, mock_ctx)
            
        # The function continues processing and returns results with errors for failed sources
        assert "google_scholar" in result
        assert "error" in result["google_scholar"][0]
        assert "Search failed: General error" in result["google_scholar"][0]["error"]
        mock_ctx.error.assert_called_with("Search failed for google_scholar: General error")
    
    @pytest.mark.asyncio
    async def test_search_multiple_sources_no_context(self):
        """Test multi-source search without context."""
        mock_gs_results = [{"title": "GS Paper", "authors": ["John Doe"]}]
        
        with patch('src.mcp_citation.tools.search_tools.google_scholar_search', return_value=mock_gs_results):
            result = await search_multiple_sources("test", ["google_scholar"], 5, None)
            
        expected = {"google_scholar": mock_gs_results}
        assert result == expected
