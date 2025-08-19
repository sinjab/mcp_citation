"""
Tests for citation data models.

This module tests the Pydantic models used for request/response validation.
"""

import pytest
from pydantic import ValidationError

from src.mcp_citation.models.requests import (
    CitationSearchRequest,
    AdvancedSearchRequest,
    CitationFormatRequest,
    BibliographyRequest
)

from src.mcp_citation.models.responses import (
    CitationResult,
    AuthorInfo
)


class TestCitationSearchRequest:
    """Test CitationSearchRequest model validation."""
    
    def test_valid_request(self):
        """Test valid citation search request."""
        request = CitationSearchRequest(
            query="machine learning",
            num_results=10,
            source="google_scholar"
        )
        assert request.query == "machine learning"
        assert request.num_results == 10
        assert request.source == "google_scholar"
    
    def test_default_values(self):
        """Test default values are set correctly."""
        request = CitationSearchRequest(query="test query")
        assert request.num_results == 5
        assert request.source == "google_scholar"
    
    def test_invalid_source(self):
        """Test validation of invalid source."""
        with pytest.raises(ValidationError):
            CitationSearchRequest(
                query="test query",
                source="invalid_source"
            )
    
    def test_query_length_validation(self):
        """Test query length validation."""
        # Too short
        with pytest.raises(ValidationError):
            CitationSearchRequest(query="")
        
        # Too long
        with pytest.raises(ValidationError):
            CitationSearchRequest(query="x" * 501)
    
    def test_num_results_validation(self):
        """Test number of results validation."""
        # Too few
        with pytest.raises(ValidationError):
            CitationSearchRequest(query="test", num_results=0)
        
        # Too many
        with pytest.raises(ValidationError):
            CitationSearchRequest(query="test", num_results=51)


class TestAdvancedSearchRequest:
    """Test AdvancedSearchRequest model validation."""
    
    def test_valid_request(self):
        """Test valid advanced search request."""
        request = AdvancedSearchRequest(
            query="deep learning",
            author="Geoffrey Hinton",
            year_range=(2010, 2020),
            num_results=15
        )
        assert request.query == "deep learning"
        assert request.author == "Geoffrey Hinton"
        assert request.year_range == (2010, 2020)
        assert request.num_results == 15
    
    def test_year_range_validation(self):
        """Test year range validation."""
        # Valid range
        request = AdvancedSearchRequest(
            query="test",
            year_range=(2000, 2020)
        )
        assert request.year_range == (2000, 2020)
        
        # Invalid range (start > end)
        with pytest.raises(ValidationError):
            AdvancedSearchRequest(
                query="test",
                year_range=(2020, 2000)
            )
        
        # Invalid range (not tuple)
        with pytest.raises(ValidationError):
            AdvancedSearchRequest(
                query="test",
                year_range="2000-2020"  # String instead of tuple
            )
        
        # Invalid range (wrong length)
        with pytest.raises(ValidationError):
            AdvancedSearchRequest(
                query="test",
                year_range=(2000,)
            )
    
    def test_year_bounds_validation(self):
        """Test year bounds validation."""
        # Too early
        with pytest.raises(ValidationError):
            AdvancedSearchRequest(
                query="test",
                year_range=(1799, 2020)
            )
        
        # Too late
        with pytest.raises(ValidationError):
            AdvancedSearchRequest(
                query="test",
                year_range=(2000, 2031)
            )


class TestCitationFormatRequest:
    """Test CitationFormatRequest model validation."""
    
    def test_valid_request(self):
        """Test valid citation format request."""
        article_data = {
            'title': 'Test Paper',
            'authors': 'John Doe',
            'year': '2023'
        }
        request = CitationFormatRequest(
            article_data=article_data,
            style="apa"
        )
        assert request.article_data == article_data
        assert request.style == "apa"
    
    def test_style_validation(self):
        """Test citation style validation."""
        article_data = {'title': 'Test', 'authors': 'Author'}
        
        # Valid styles
        for style in ['apa', 'mla', 'chicago']:
            request = CitationFormatRequest(
                article_data=article_data,
                style=style
            )
            assert request.style == style
        
        # Invalid style
        with pytest.raises(ValidationError):
            CitationFormatRequest(
                article_data=article_data,
                style="invalid_style"
            )
    
    def test_style_case_insensitive(self):
        """Test that style is converted to lowercase."""
        article_data = {'title': 'Test', 'authors': 'Author'}
        request = CitationFormatRequest(
            article_data=article_data,
            style="APA"
        )
        assert request.style == "apa"


class TestBibliographyRequest:
    """Test BibliographyRequest model validation."""
    
    def test_valid_request(self):
        """Test valid bibliography request."""
        articles = [
            {'title': 'Paper 1', 'authors': 'Author 1'},
            {'title': 'Paper 2', 'authors': 'Author 2'}
        ]
        request = BibliographyRequest(
            articles=articles,
            style="mla"
        )
        assert request.articles == articles
        assert request.style == "mla"
    
    def test_empty_articles(self):
        """Test that empty articles list is valid."""
        request = BibliographyRequest(articles=[])
        assert request.articles == []


class TestCitationResult:
    """Test CitationResult model."""
    
    def test_valid_result(self):
        """Test valid citation result."""
        result = CitationResult(
            title="Test Paper",
            authors="John Doe",
            abstract="Test abstract",
            url="http://example.com",
            source="Google Scholar",
            year="2023"
        )
        assert result.title == "Test Paper"
        assert result.authors == "John Doe"
        assert result.abstract == "Test abstract"
        assert result.url == "http://example.com"
        assert result.source == "Google Scholar"
        assert result.year == "2023"
    
    def test_optional_fields(self):
        """Test optional fields are handled correctly."""
        result = CitationResult(
            title="Test Paper",
            authors="John Doe",
            source="Google Scholar"
        )
        assert result.abstract == ""
        assert result.url == ""
        assert result.year is None
        assert result.pmid is None


class TestAuthorInfo:
    """Test AuthorInfo model."""
    
    def test_valid_author_info(self):
        """Test valid author information."""
        author_info = AuthorInfo(
            name="John Doe",
            affiliation="University of Testing",
            interests=["machine learning", "AI"],
            citedby=150,
            publications=[
                {"title": "Paper 1", "year": "2023", "citations": 50},
                {"title": "Paper 2", "year": "2022", "citations": 100}
            ]
        )
        assert author_info.name == "John Doe"
        assert author_info.affiliation == "University of Testing"
        assert author_info.interests == ["machine learning", "AI"]
        assert author_info.citedby == 150
        assert len(author_info.publications) == 2
    
    def test_default_values(self):
        """Test default values are set correctly."""
        author_info = AuthorInfo(name="John Doe")
        assert author_info.affiliation == ""
        assert author_info.interests == []
        assert author_info.citedby == 0
        assert author_info.publications == []
