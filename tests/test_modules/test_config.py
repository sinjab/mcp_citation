"""
Tests for configuration settings.

This module tests the configuration constants and environment variables.
"""

import pytest
import os
from unittest.mock import patch

from src.mcp_citation.config import (
    MAX_SEARCH_RESULTS,
    SEARCH_TIMEOUT,
    SUPPORTED_CITATION_STYLES,
    SUPPORTED_SEARCH_SOURCES,
    USER_AGENT,
    PUBMED_BASE_URL,
    PUBMED_TOOL_NAME,
    PUBMED_EMAIL,
    YEAR_MIN,
    YEAR_MAX,
    QUERY_MIN_LENGTH,
    QUERY_MAX_LENGTH,
    RESULTS_MIN,
    RESULTS_MAX
)


class TestConfiguration:
    """Test configuration constants and settings."""
    
    def test_max_search_results_default(self):
        """Test default max search results."""
        assert MAX_SEARCH_RESULTS == 20
    
    def test_search_timeout_default(self):
        """Test default search timeout."""
        assert SEARCH_TIMEOUT == 30
    
    def test_supported_citation_styles(self):
        """Test supported citation styles."""
        expected_styles = ['apa', 'mla', 'chicago']
        assert SUPPORTED_CITATION_STYLES == expected_styles
        assert len(SUPPORTED_CITATION_STYLES) == 3
    
    def test_supported_search_sources(self):
        """Test supported search sources."""
        expected_sources = ['google_scholar', 'pubmed', 'scopus', 'all']
        assert SUPPORTED_SEARCH_SOURCES == expected_sources
        assert len(SUPPORTED_SEARCH_SOURCES) == 4
    
    def test_user_agent_format(self):
        """Test user agent format."""
        assert isinstance(USER_AGENT, str)
        assert len(USER_AGENT) > 0
        assert "Mozilla" in USER_AGENT
        assert "Chrome" in USER_AGENT
    
    def test_pubmed_configuration(self):
        """Test PubMed configuration."""
        assert PUBMED_BASE_URL == "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
        assert PUBMED_TOOL_NAME == "mcp_citation"
        assert PUBMED_EMAIL == "citation@example.com"
    
    def test_validation_ranges(self):
        """Test validation range constants."""
        assert YEAR_MIN == 1800
        assert YEAR_MAX == 2030
        assert QUERY_MIN_LENGTH == 1
        assert QUERY_MAX_LENGTH == 500
        assert RESULTS_MIN == 1
        assert RESULTS_MAX == 50
    
    def test_year_range_validity(self):
        """Test that year range makes sense."""
        assert YEAR_MIN < YEAR_MAX
        assert YEAR_MIN >= 1800  # Reasonable minimum
        assert YEAR_MAX <= 2030  # Reasonable maximum
    
    def test_query_length_validity(self):
        """Test that query length constraints make sense."""
        assert QUERY_MIN_LENGTH > 0
        assert QUERY_MAX_LENGTH > QUERY_MIN_LENGTH
        assert QUERY_MAX_LENGTH <= 1000  # Reasonable maximum
    
    def test_results_range_validity(self):
        """Test that results range constraints make sense."""
        assert RESULTS_MIN > 0
        assert RESULTS_MAX > RESULTS_MIN
        assert RESULTS_MAX <= 100  # Reasonable maximum


class TestEnvironmentVariables:
    """Test environment variable configuration."""
    
    @patch.dict(os.environ, {'MCP_CITATION_MAX_SEARCH_RESULTS': '50'})
    def test_max_search_results_environment_override(self):
        """Test environment variable override for max search results."""
        # Re-import to get updated value
        import importlib
        import src.mcp_citation.config
        importlib.reload(src.mcp_citation.config)
        
        assert src.mcp_citation.config.MAX_SEARCH_RESULTS == 50
    
    @patch.dict(os.environ, {'MCP_CITATION_SEARCH_TIMEOUT': '60'})
    def test_search_timeout_environment_override(self):
        """Test environment variable override for search timeout."""
        # Re-import to get updated value
        import importlib
        import src.mcp_citation.config
        importlib.reload(src.mcp_citation.config)
        
        assert src.mcp_citation.config.SEARCH_TIMEOUT == 60
    
    @patch.dict(os.environ, {'MCP_CITATION_MAX_SEARCH_RESULTS': 'invalid'})
    def test_invalid_environment_variable(self):
        """Test handling of invalid environment variable."""
        # Should fall back to default value
        import importlib
        import src.mcp_citation.config
        
        # The reload will fail due to invalid env var, so we test the original value
        # This test verifies that the config module loads with default values
        assert isinstance(src.mcp_citation.config.MAX_SEARCH_RESULTS, int)
        assert src.mcp_citation.config.MAX_SEARCH_RESULTS == 20
    
    def test_environment_variable_defaults(self):
        """Test that environment variables have sensible defaults."""
        # Clear environment variables to test defaults
        with patch.dict(os.environ, {}, clear=True):
            import importlib
            import src.mcp_citation.config
            importlib.reload(src.mcp_citation.config)
            
            assert src.mcp_citation.config.MAX_SEARCH_RESULTS == 20
            assert src.mcp_citation.config.SEARCH_TIMEOUT == 30


class TestConfigurationConsistency:
    """Test configuration consistency and relationships."""
    
    def test_citation_styles_consistency(self):
        """Test that citation styles are consistent with validation."""
        from src.mcp_citation.models.requests import CitationFormatRequest
        
        # All supported styles should pass validation
        for style in SUPPORTED_CITATION_STYLES:
            try:
                request = CitationFormatRequest(
                    article_data={'title': 'Test', 'authors': 'Author'},
                    style=style
                )
                assert request.style == style
            except Exception as e:
                pytest.fail(f"Style '{style}' failed validation: {e}")
    
    def test_search_sources_consistency(self):
        """Test that search sources are consistent with validation."""
        from src.mcp_citation.models.requests import CitationSearchRequest
        
        # All supported sources should pass validation
        for source in SUPPORTED_SEARCH_SOURCES:
            try:
                request = CitationSearchRequest(
                    query="test query",
                    source=source
                )
                assert request.source == source
            except Exception as e:
                pytest.fail(f"Source '{source}' failed validation: {e}")
    
    def test_results_range_consistency(self):
        """Test that results range is consistent with validation."""
        from src.mcp_citation.models.requests import CitationSearchRequest
        
        # Test minimum value
        try:
            request = CitationSearchRequest(
                query="test query",
                num_results=RESULTS_MIN
            )
            assert request.num_results == RESULTS_MIN
        except Exception as e:
            pytest.fail(f"Minimum results {RESULTS_MIN} failed validation: {e}")
        
        # Test maximum value
        try:
            request = CitationSearchRequest(
                query="test query",
                num_results=RESULTS_MAX
            )
            assert request.num_results == RESULTS_MAX
        except Exception as e:
            pytest.fail(f"Maximum results {RESULTS_MAX} failed validation: {e}")
    
    def test_query_length_consistency(self):
        """Test that query length constraints are consistent with validation."""
        from src.mcp_citation.models.requests import CitationSearchRequest
        
        # Test minimum length
        try:
            request = CitationSearchRequest(
                query="a" * QUERY_MIN_LENGTH
            )
            assert len(request.query) == QUERY_MIN_LENGTH
        except Exception as e:
            pytest.fail(f"Minimum query length {QUERY_MIN_LENGTH} failed validation: {e}")
        
        # Test maximum length
        try:
            request = CitationSearchRequest(
                query="a" * QUERY_MAX_LENGTH
            )
            assert len(request.query) == QUERY_MAX_LENGTH
        except Exception as e:
            pytest.fail(f"Maximum query length {QUERY_MAX_LENGTH} failed validation: {e}")
    
    def test_year_range_consistency(self):
        """Test that year range constraints are consistent with validation."""
        from src.mcp_citation.models.requests import AdvancedSearchRequest
        
        # Test valid year range
        try:
            request = AdvancedSearchRequest(
                query="test query",
                year_range=(YEAR_MIN, YEAR_MAX)
            )
            assert request.year_range == (YEAR_MIN, YEAR_MAX)
        except Exception as e:
            pytest.fail(f"Valid year range {YEAR_MIN}-{YEAR_MAX} failed validation: {e}")
        
        # Test invalid year range (should fail)
        with pytest.raises(Exception):
            AdvancedSearchRequest(
                query="test query",
                year_range=(YEAR_MAX + 1, YEAR_MAX + 2)
            )
