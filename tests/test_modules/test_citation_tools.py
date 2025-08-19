"""
Tests for citation tools module.

This module tests the MCP tool implementations for citation formatting,
bibliography generation, and author profile retrieval.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from typing import Dict, Any, List

from src.mcp_citation.tools.citation_tools import (
    get_author_profile,
    format_citation_style,
    create_citation_bibliography
)


class TestGetAuthorProfile:
    """Test get_author_profile function."""
    
    @pytest.mark.asyncio
    async def test_get_author_profile_success(self):
        """Test successful author profile retrieval."""
        mock_ctx = AsyncMock()
        mock_author_info = {
            "name": "John Doe",
            "affiliation": "University of Example",
            "citations": 150,
            "publications": ["Paper 1", "Paper 2"]
        }
        
        with patch('src.mcp_citation.tools.citation_tools.get_author_info', return_value=mock_author_info):
            result = await get_author_profile("John Doe", mock_ctx)
            
        assert result == mock_author_info
        # Check that both info calls were made (order may vary)
        mock_ctx.info.assert_any_call("Retrieving author profile for: John Doe")
        mock_ctx.info.assert_any_call("Retrieved profile for John Doe")
    
    @pytest.mark.asyncio
    async def test_get_author_profile_empty_name(self):
        """Test author profile with empty name."""
        mock_ctx = AsyncMock()
        
        result = await get_author_profile("", mock_ctx)
        
        assert result == {"error": "Empty or invalid author name"}
        mock_ctx.error.assert_called_with("Empty or invalid author name")
    
    @pytest.mark.asyncio
    async def test_get_author_profile_whitespace_name(self):
        """Test author profile with whitespace-only name."""
        mock_ctx = AsyncMock()
        
        result = await get_author_profile("   ", mock_ctx)
        
        assert result == {"error": "Empty or invalid author name"}
        mock_ctx.error.assert_called_with("Empty or invalid author name")
    
    @pytest.mark.asyncio
    async def test_get_author_profile_none_name(self):
        """Test author profile with None name."""
        mock_ctx = AsyncMock()
        
        result = await get_author_profile(None, mock_ctx)
        
        assert result == {"error": "Empty or invalid author name"}
        mock_ctx.error.assert_called_with("Empty or invalid author name")
    
    @pytest.mark.asyncio
    async def test_get_author_profile_search_error(self):
        """Test author profile when search returns error."""
        mock_ctx = AsyncMock()
        mock_author_info = {"error": "Author not found"}
        
        with patch('src.mcp_citation.tools.citation_tools.get_author_info', return_value=mock_author_info):
            result = await get_author_profile("Unknown Author", mock_ctx)
            
        assert result == mock_author_info
        mock_ctx.error.assert_called_with("Failed to get author profile: Author not found")
    
    @pytest.mark.asyncio
    async def test_get_author_profile_exception(self):
        """Test author profile when exception occurs."""
        mock_ctx = AsyncMock()
        
        with patch('src.mcp_citation.tools.citation_tools.get_author_info', side_effect=Exception("Network error")):
            result = await get_author_profile("John Doe", mock_ctx)
            
        assert result == {"error": "Failed to get author profile: Network error"}
        mock_ctx.error.assert_called_with("Failed to get author profile: Network error")
    
    @pytest.mark.asyncio
    async def test_get_author_profile_no_context(self):
        """Test author profile without context."""
        mock_author_info = {
            "name": "John Doe",
            "affiliation": "University of Example"
        }
        
        with patch('src.mcp_citation.tools.citation_tools.get_author_info', return_value=mock_author_info):
            result = await get_author_profile("John Doe", None)
            
        assert result == mock_author_info


class TestFormatCitationStyle:
    """Test format_citation_style function."""
    
    @pytest.mark.asyncio
    async def test_format_citation_style_apa_success(self):
        """Test successful APA citation formatting."""
        mock_ctx = AsyncMock()
        article_data = {
            "title": "Example Paper",
            "authors": ["John Doe", "Jane Smith"],
            "year": 2023,
            "journal": "Example Journal"
        }
        expected_citation = "Doe, J., & Smith, J. (2023). Example Paper. Example Journal."
        
        with patch('src.mcp_citation.tools.citation_tools.format_citation', return_value=expected_citation):
            result = await format_citation_style(article_data, "apa", mock_ctx)
            
        assert result == expected_citation
        # Check that both info calls were made (order may vary)
        mock_ctx.info.assert_any_call("Formatting citation in APA style")
        mock_ctx.info.assert_any_call("Citation formatted successfully in APA style")
    
    @pytest.mark.asyncio
    async def test_format_citation_style_mla_success(self):
        """Test successful MLA citation formatting."""
        mock_ctx = AsyncMock()
        article_data = {"title": "Example Paper", "authors": ["John Doe"]}
        expected_citation = "Doe, John. \"Example Paper.\""
        
        with patch('src.mcp_citation.tools.citation_tools.format_citation', return_value=expected_citation):
            result = await format_citation_style(article_data, "mla", mock_ctx)
            
        assert result == expected_citation
        mock_ctx.info.assert_any_call("Formatting citation in MLA style")
    
    @pytest.mark.asyncio
    async def test_format_citation_style_chicago_success(self):
        """Test successful Chicago citation formatting."""
        mock_ctx = AsyncMock()
        article_data = {"title": "Example Paper", "authors": ["John Doe"]}
        expected_citation = "Doe, John. \"Example Paper.\""
        
        with patch('src.mcp_citation.tools.citation_tools.format_citation', return_value=expected_citation):
            result = await format_citation_style(article_data, "chicago", mock_ctx)
            
        assert result == expected_citation
        mock_ctx.info.assert_any_call("Formatting citation in CHICAGO style")
    
    @pytest.mark.asyncio
    async def test_format_citation_style_no_article_data(self):
        """Test citation formatting with no article data."""
        mock_ctx = AsyncMock()
        
        result = await format_citation_style(None, "apa", mock_ctx)
        
        assert result == "Error: No article data provided"
        mock_ctx.error.assert_called_with("No article data provided")
    
    @pytest.mark.asyncio
    async def test_format_citation_style_empty_article_data(self):
        """Test citation formatting with empty article data."""
        mock_ctx = AsyncMock()
        
        result = await format_citation_style({}, "apa", mock_ctx)
        
        assert result == "Error: No article data provided"
        mock_ctx.error.assert_called_with("No article data provided")
    
    @pytest.mark.asyncio
    async def test_format_citation_style_invalid_article_data_type(self):
        """Test citation formatting with invalid article data type."""
        mock_ctx = AsyncMock()
        
        result = await format_citation_style("invalid", "apa", mock_ctx)
        
        assert result == "Error: Invalid article data format"
        mock_ctx.error.assert_called_with("Invalid article data format")
    
    @pytest.mark.asyncio
    async def test_format_citation_style_unsupported_style(self):
        """Test citation formatting with unsupported style."""
        mock_ctx = AsyncMock()
        article_data = {"title": "Example Paper"}
        
        result = await format_citation_style(article_data, "invalid", mock_ctx)
        
        assert result == "Error: Unsupported citation style: invalid"
        mock_ctx.error.assert_called_with("Unsupported citation style: invalid")
    
    @pytest.mark.asyncio
    async def test_format_citation_style_formatting_error(self):
        """Test citation formatting when formatter returns error."""
        mock_ctx = AsyncMock()
        article_data = {"title": "Example Paper"}
        
        with patch('src.mcp_citation.tools.citation_tools.format_citation', return_value="Error: Invalid data"):
            result = await format_citation_style(article_data, "apa", mock_ctx)
            
        assert result == "Error: Invalid data"
        mock_ctx.error.assert_called_with("Citation formatting failed: Error: Invalid data")
    
    @pytest.mark.asyncio
    async def test_format_citation_style_exception(self):
        """Test citation formatting when exception occurs."""
        mock_ctx = AsyncMock()
        article_data = {"title": "Example Paper"}
        
        with patch('src.mcp_citation.tools.citation_tools.format_citation', side_effect=Exception("Format error")):
            result = await format_citation_style(article_data, "apa", mock_ctx)
            
        assert result == "Error formatting citation: Format error"
        mock_ctx.error.assert_called_with("Citation formatting failed: Format error")
    
    @pytest.mark.asyncio
    async def test_format_citation_style_no_context(self):
        """Test citation formatting without context."""
        article_data = {"title": "Example Paper"}
        expected_citation = "Doe, J. (2023). Example Paper."
        
        with patch('src.mcp_citation.tools.citation_tools.format_citation', return_value=expected_citation):
            result = await format_citation_style(article_data, "apa", None)
            
        assert result == expected_citation


class TestCreateCitationBibliography:
    """Test create_citation_bibliography function."""
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_apa_success(self):
        """Test successful APA bibliography creation."""
        mock_ctx = AsyncMock()
        articles = [
            {"title": "Paper 1", "authors": ["John Doe"]},
            {"title": "Paper 2", "authors": ["Jane Smith"]}
        ]
        expected_bibliography = [
            "Doe, J. (2023). Paper 1.",
            "Smith, J. (2023). Paper 2."
        ]
        
        with patch('src.mcp_citation.tools.citation_tools.create_bibliography', return_value=expected_bibliography):
            result = await create_citation_bibliography(articles, "apa", mock_ctx)
            
        assert result == expected_bibliography
        # Check that both info calls were made (order may vary)
        mock_ctx.info.assert_any_call("Creating bibliography in APA style for 2 articles")
        mock_ctx.info.assert_any_call("Bibliography created successfully with 2 citations")
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_mla_success(self):
        """Test successful MLA bibliography creation."""
        mock_ctx = AsyncMock()
        articles = [{"title": "Paper 1", "authors": ["John Doe"]}]
        expected_bibliography = ["Doe, John. \"Paper 1.\""]
        
        with patch('src.mcp_citation.tools.citation_tools.create_bibliography', return_value=expected_bibliography):
            result = await create_citation_bibliography(articles, "mla", mock_ctx)
            
        assert result == expected_bibliography
        mock_ctx.info.assert_any_call("Creating bibliography in MLA style for 1 articles")
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_chicago_success(self):
        """Test successful Chicago bibliography creation."""
        mock_ctx = AsyncMock()
        articles = [{"title": "Paper 1", "authors": ["John Doe"]}]
        expected_bibliography = ["Doe, John. \"Paper 1.\""]
        
        with patch('src.mcp_citation.tools.citation_tools.create_bibliography', return_value=expected_bibliography):
            result = await create_citation_bibliography(articles, "chicago", mock_ctx)
            
        assert result == expected_bibliography
        mock_ctx.info.assert_any_call("Creating bibliography in CHICAGO style for 1 articles")
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_no_articles(self):
        """Test bibliography creation with no articles."""
        mock_ctx = AsyncMock()
        
        result = await create_citation_bibliography(None, "apa", mock_ctx)
        
        assert result == ["Error: No articles provided"]
        mock_ctx.error.assert_called_with("No articles provided")
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_empty_articles(self):
        """Test bibliography creation with empty articles list."""
        mock_ctx = AsyncMock()
        
        result = await create_citation_bibliography([], "apa", mock_ctx)
        
        assert result == ["Error: No articles provided"]
        mock_ctx.error.assert_called_with("No articles provided")
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_invalid_articles_type(self):
        """Test bibliography creation with invalid articles type."""
        mock_ctx = AsyncMock()
        
        result = await create_citation_bibliography("invalid", "apa", mock_ctx)
        
        assert result == ["Error: Invalid articles format"]
        mock_ctx.error.assert_called_with("Invalid articles format")
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_unsupported_style(self):
        """Test bibliography creation with unsupported style."""
        mock_ctx = AsyncMock()
        articles = [{"title": "Paper 1"}]
        
        result = await create_citation_bibliography(articles, "invalid", mock_ctx)
        
        assert result == ["Error: Unsupported citation style: invalid"]
        mock_ctx.error.assert_called_with("Unsupported citation style: invalid")
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_creation_error(self):
        """Test bibliography creation when creator returns error."""
        mock_ctx = AsyncMock()
        articles = [{"title": "Paper 1"}]
        
        with patch('src.mcp_citation.tools.citation_tools.create_bibliography', return_value=["Error: Invalid data"]):
            result = await create_citation_bibliography(articles, "apa", mock_ctx)
            
        assert result == ["Error: Invalid data"]
        mock_ctx.error.assert_called_with("Bibliography creation failed: Error: Invalid data")
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_exception(self):
        """Test bibliography creation when exception occurs."""
        mock_ctx = AsyncMock()
        articles = [{"title": "Paper 1"}]
        
        with patch('src.mcp_citation.tools.citation_tools.create_bibliography', side_effect=Exception("Creation error")):
            result = await create_citation_bibliography(articles, "apa", mock_ctx)
            
        assert result == ["Error creating bibliography: Creation error"]
        mock_ctx.error.assert_called_with("Bibliography creation failed: Creation error")
    
    @pytest.mark.asyncio
    async def test_create_citation_bibliography_no_context(self):
        """Test bibliography creation without context."""
        articles = [{"title": "Paper 1", "authors": ["John Doe"]}]
        expected_bibliography = ["Doe, J. (2023). Paper 1."]
        
        with patch('src.mcp_citation.tools.citation_tools.create_bibliography', return_value=expected_bibliography):
            result = await create_citation_bibliography(articles, "apa", None)
            
        assert result == expected_bibliography
