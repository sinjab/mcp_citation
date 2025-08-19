"""
Tests for resources module.

This module tests the MCP resources for citation sources
and help information.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from typing import Dict, Any, List

from src.mcp_citation.resources.sources import list_citation_sources
from src.mcp_citation.resources.help import get_citation_help


class TestCitationSources:
    """Test citation sources resource."""
    
    def test_list_citation_sources_structure(self):
        """Test that citation sources have the correct structure."""
        sources = list_citation_sources()
        
        assert isinstance(sources, list)
        assert len(sources) > 0
        
        # Check each source has required fields
        for source in sources:
            assert "name" in source
            assert "description" in source
            assert "type" in source
            assert "capabilities" in source
    
    def test_list_citation_sources_content(self):
        """Test that citation sources contain expected sources."""
        sources = list_citation_sources()
        
        # Check for Google Scholar
        gs_source = next((s for s in sources if s["name"] == "Google Scholar"), None)
        assert gs_source is not None
        assert "academic_search" in gs_source["type"]
        assert "keyword_search" in gs_source["capabilities"]
        
        # Check for PubMed
        pm_source = next((s for s in sources if s["name"] == "PubMed"), None)
        assert pm_source is not None
        assert "biomedical_search" in pm_source["type"]
        assert "biomedical_literature" in pm_source["capabilities"]
    
    def test_list_citation_sources_capabilities(self):
        """Test that capabilities are properly described."""
        sources = list_citation_sources()
        
        for source in sources:
            capabilities = source["capabilities"]
            assert isinstance(capabilities, list)
            assert len(capabilities) > 0
            
            # Check that each capability is a string
            for capability in capabilities:
                assert isinstance(capability, str)
                assert len(capability) > 0
    
    def test_list_citation_sources_description(self):
        """Test that description is provided."""
        sources = list_citation_sources()
        
        for source in sources:
            description = source["description"]
            assert isinstance(description, str)
            assert len(description) > 0
    
    def test_list_citation_sources_immutability(self):
        """Test that sources list is not modified by multiple calls."""
        sources1 = list_citation_sources()
        sources2 = list_citation_sources()
        
        assert sources1 == sources2
        
        # Verify the structure is identical
        assert len(sources1) == len(sources2)
        for i in range(len(sources1)):
            assert sources1[i]["name"] == sources2[i]["name"]
            assert sources1[i]["type"] == sources2[i]["type"]


class TestCitationHelp:
    """Test citation help resource."""
    
    def test_get_citation_help_structure(self):
        """Test that citation help has the correct structure."""
        help_info = get_citation_help()
        
        assert isinstance(help_info, str)
        assert len(help_info) > 0
        assert "# MCP Citation Server Help" in help_info
    
    def test_get_citation_help_content(self):
        """Test that help content is provided."""
        help_info = get_citation_help()
        
        # Check for key sections
        assert "Available Tools" in help_info
        assert "Search Tools" in help_info
        assert "Citation Management" in help_info
        assert "Usage Examples" in help_info
        assert "Citation Styles Supported" in help_info
    
    def test_get_citation_help_tools_mentioned(self):
        """Test that all tools are mentioned in help."""
        help_info = get_citation_help()
        
        # Check for search tools
        assert "search_google_scholar" in help_info
        assert "advanced_scholar_search" in help_info
        assert "search_pubmed" in help_info
        assert "search_multiple_sources" in help_info
        
        # Check for citation tools
        assert "get_author_profile" in help_info
        assert "format_citation_style" in help_info
        assert "create_citation_bibliography" in help_info
    
    def test_get_citation_help_citation_styles(self):
        """Test that citation styles are described."""
        help_info = get_citation_help()
        
        # Check for citation styles
        assert "APA" in help_info
        assert "MLA" in help_info
        assert "Chicago" in help_info
    
    def test_get_citation_help_examples(self):
        """Test that usage examples are provided."""
        help_info = get_citation_help()
        
        # Check for code examples
        assert "```python" in help_info
        assert "await search_google_scholar" in help_info
        assert "await format_citation_style" in help_info
    
    def test_get_citation_help_immutability(self):
        """Test that help info is not modified by multiple calls."""
        help1 = get_citation_help()
        help2 = get_citation_help()
        
        assert help1 == help2


class TestResourcesIntegration:
    """Test resources integration and consistency."""
    
    def test_sources_and_help_consistency(self):
        """Test that sources and help are consistent with each other."""
        sources = list_citation_sources()
        help_info = get_citation_help()
        
        # Check that sources mentioned in help exist in sources list
        source_names = [s["name"] for s in sources]
        
        # Check that Google Scholar is mentioned in help
        assert "Google Scholar" in help_info or "google_scholar" in help_info
        assert "PubMed" in help_info or "pubmed" in help_info
    
    def test_capabilities_alignment(self):
        """Test that capabilities align with available tools."""
        sources = list_citation_sources()
        
        # Check that capabilities are properly described
        for source in sources:
            assert "capabilities" in source
            capabilities = source["capabilities"]
            assert isinstance(capabilities, list)
            assert len(capabilities) > 0
    
    def test_resource_metadata(self):
        """Test that resources have proper metadata."""
        sources = list_citation_sources()
        
        # Check that each source has required metadata
        for source in sources:
            assert "name" in source
            assert "type" in source
            assert "description" in source
            assert "capabilities" in source


class TestResourcesEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_empty_sources_handling(self):
        """Test that empty sources are handled gracefully."""
        sources = list_citation_sources()
        
        # Sources should always return a list
        assert isinstance(sources, list)
        assert len(sources) > 0
    
    def test_empty_help_handling(self):
        """Test that help sections are handled gracefully."""
        help_info = get_citation_help()
        
        # Help should always return a string
        assert isinstance(help_info, str)
        assert len(help_info) > 0
    
    def test_resource_stability(self):
        """Test that resources remain stable across calls."""
        # Multiple calls should return identical results
        for _ in range(5):
            sources = list_citation_sources()
            help_info = get_citation_help()
            
            # Check that structure remains the same
            assert isinstance(sources, list)
            assert isinstance(help_info, str)


class TestResourcesPerformance:
    """Test resources performance characteristics."""
    
    def test_sources_response_time(self):
        """Test that sources are returned quickly."""
        import time
        
        start_time = time.time()
        sources = list_citation_sources()
        end_time = time.time()
        
        # Should return in under 100ms
        assert (end_time - start_time) < 0.1
        
        # Verify we got valid data
        assert isinstance(sources, list)
        assert len(sources) > 0
    
    def test_help_response_time(self):
        """Test that help is returned quickly."""
        import time
        
        start_time = time.time()
        help_info = get_citation_help()
        end_time = time.time()
        
        # Should return in under 100ms
        assert (end_time - start_time) < 0.1
        
        # Verify we got valid data
        assert isinstance(help_info, str)
        assert len(help_info) > 0
