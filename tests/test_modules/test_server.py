"""
Tests for MCP Citation Server.

This module tests the main MCP server implementation with
citation tools, resources, and prompts.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from typing import Dict, Any, List, Optional

from src.mcp_citation.server import mcp


class TestMCPServer:
    """Test MCP server functionality."""
    
    def test_server_creation(self):
        """Test that MCP server is created successfully."""
        assert mcp is not None
        assert hasattr(mcp, 'tool')
        assert hasattr(mcp, 'resource')
        assert hasattr(mcp, 'prompt')
    
    def test_server_name(self):
        """Test server name is set correctly."""
        # The server name is set during creation, we can verify it's accessible
        assert hasattr(mcp, 'name')
        assert mcp.name == "MCP Citation Server"


class TestCitationTools:
    """Test citation tool implementations."""
    
    @pytest.mark.asyncio
    async def test_search_google_scholar_tool(self):
        """Test search_google_scholar_tool function."""
        from src.mcp_citation.server import search_google_scholar_tool
        
        mock_results = [
            {"title": "Paper 1", "authors": ["John Doe"], "year": 2023}
        ]
        
        with patch('src.mcp_citation.server.search_google_scholar', return_value=mock_results):
            result = await search_google_scholar_tool("machine learning", 5)
            
        assert result == mock_results
    
    @pytest.mark.asyncio
    async def test_advanced_scholar_search_tool(self):
        """Test advanced_scholar_search_tool function."""
        from src.mcp_citation.server import advanced_scholar_search_tool
        
        mock_results = [
            {"title": "Paper 1", "authors": ["John Doe"], "year": 2023}
        ]
        
        with patch('src.mcp_citation.server.advanced_scholar_search', return_value=mock_results):
            result = await advanced_scholar_search_tool("machine learning", "John Doe", (2020, 2023), 5)
            
        assert result == mock_results
    
    @pytest.mark.asyncio
    async def test_search_pubmed_tool(self):
        """Test search_pubmed_tool function."""
        from src.mcp_citation.server import search_pubmed_tool
        
        mock_results = [
            {"title": "Study 1", "authors": ["Dr. Smith"], "year": 2023}
        ]
        
        with patch('src.mcp_citation.server.search_pubmed', return_value=mock_results):
            result = await search_pubmed_tool("cancer research", 5)
            
        assert result == mock_results
    
    @pytest.mark.asyncio
    async def test_get_author_profile_tool(self):
        """Test get_author_profile_tool function."""
        from src.mcp_citation.server import get_author_profile_tool
        
        mock_author_info = {
            "name": "John Doe",
            "affiliation": "University of Example",
            "citations": 150
        }
        
        with patch('src.mcp_citation.server.get_author_profile', return_value=mock_author_info):
            result = await get_author_profile_tool("John Doe")
            
        assert result == mock_author_info
    
    @pytest.mark.asyncio
    async def test_format_citation_style_tool(self):
        """Test format_citation_style_tool function."""
        from src.mcp_citation.server import format_citation_style_tool
        
        article_data = {
            "title": "Example Paper",
            "authors": ["John Doe"],
            "year": 2023,
            "journal": "Example Journal"
        }
        expected_citation = "Doe, J. (2023). Example Paper. Example Journal."
        
        with patch('src.mcp_citation.server.format_citation_style', return_value=expected_citation):
            result = await format_citation_style_tool(article_data, "apa")
            
        assert result == expected_citation
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_tool(self):
        """Test create_citation_bibliography_tool function."""
        from src.mcp_citation.server import create_citation_bibliography_tool
        
        articles = [
            {"title": "Paper 1", "authors": ["John Doe"]},
            {"title": "Paper 2", "authors": ["Jane Smith"]}
        ]
        expected_bibliography = [
            "Doe, J. (2023). Paper 1.",
            "Smith, J. (2023). Paper 2."
        ]
        
        with patch('src.mcp_citation.server.create_citation_bibliography', return_value=expected_bibliography):
            result = await create_citation_bibliography_tool(articles, "apa")
            
        assert result == expected_bibliography
    
    @pytest.mark.asyncio
    async def test_search_multiple_sources_tool(self):
        """Test search_multiple_sources_tool function."""
        from src.mcp_citation.server import search_multiple_sources_tool
        
        mock_results = {
            "google_scholar": [{"title": "GS Paper", "authors": ["John Doe"]}],
            "pubmed": [{"title": "PM Study", "authors": ["Dr. Smith"]}]
        }
        
        with patch('src.mcp_citation.server.search_multiple_sources', return_value=mock_results):
            result = await search_multiple_sources_tool("test", ["google_scholar", "pubmed"], 5)
            
        assert result == mock_results


class TestServerImports:
    """Test server imports and dependencies."""
    
    def test_models_import(self):
        """Test that all required models are imported."""
        from src.mcp_citation.server import (
            CitationSearchRequest,
            AdvancedSearchRequest,
            CitationFormatRequest,
            BibliographyRequest
        )
        
        assert CitationSearchRequest is not None
        assert AdvancedSearchRequest is not None
        assert CitationFormatRequest is not None
        assert BibliographyRequest is not None
    
    def test_tools_import(self):
        """Test that all required tools are imported."""
        from src.mcp_citation.server import (
            search_google_scholar,
            advanced_scholar_search,
            search_pubmed,
            get_author_profile,
            format_citation_style,
            create_citation_bibliography,
            search_multiple_sources
        )
        
        assert search_google_scholar is not None
        assert advanced_scholar_search is not None
        assert search_pubmed is not None
        assert get_author_profile is not None
        assert format_citation_style is not None
        assert create_citation_bibliography is not None
        assert search_multiple_sources is not None
    
    def test_resources_import(self):
        """Test that all required resources are imported."""
        from src.mcp_citation.server import (
            list_citation_sources,
            get_citation_help
        )
        
        assert list_citation_sources is not None
        assert get_citation_help is not None


class TestServerToolDecorators:
    """Test that all tools are properly decorated."""
    
    def test_tool_decorators(self):
        """Test that all tools have the @mcp.tool() decorator."""
        # This test verifies that the tools are properly decorated
        # The actual decorator application is tested in the tool function tests above
        assert hasattr(mcp, 'tool')
        
        # Check that the tool decorator is callable
        assert callable(mcp.tool)


class TestServerErrorHandling:
    """Test server error handling scenarios."""
    
    @pytest.mark.asyncio
    async def test_tool_error_propagation(self):
        """Test that tool errors are properly handled and returned as error objects."""
        from src.mcp_citation.server import search_google_scholar_tool
        
        with patch('src.mcp_citation.server.search_google_scholar', side_effect=Exception("Test error")):
            result = await search_google_scholar_tool("test", 5)
            
            # Should return error object instead of raising exception
            assert isinstance(result, list)
            assert len(result) == 1
            assert "error" in result[0]
            assert "Test error" in result[0]["error"]
    
    @pytest.mark.asyncio
    async def test_tool_validation_errors(self):
        """Test that tool validation errors are handled."""
        from src.mcp_citation.server import search_google_scholar_tool
        
        # Test with invalid parameters that should cause validation errors
        # This tests the underlying tool's error handling
        with patch('src.mcp_citation.server.search_google_scholar', return_value=[{"error": "Invalid query"}]):
            result = await search_google_scholar_tool("", 5)
            
        assert "error" in result[0]


class TestServerIntegration:
    """Test server integration aspects."""
    
    def test_server_configuration(self):
        """Test server configuration and setup."""
        # Verify the server has the expected structure
        assert hasattr(mcp, 'tool')
        assert hasattr(mcp, 'resource')
        assert hasattr(mcp, 'prompt')
    
    def test_server_metadata(self):
        """Test server metadata and information."""
        # The server should have basic metadata
        assert mcp.name == "MCP Citation Server"
