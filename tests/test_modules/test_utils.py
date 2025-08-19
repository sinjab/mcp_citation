"""
Tests for utility functions.

This module tests the utility functions used across the citation system.
"""

import pytest

from src.mcp_citation.utils.text_processing import clean_text, extract_year_from_authors
from src.mcp_citation.utils.validation import validate_citation_data


class TestTextProcessing:
    """Test text processing utility functions."""
    
    def test_clean_text_normal(self):
        """Test text cleaning with normal text."""
        text = "  This   is   a   test   text  "
        cleaned = clean_text(text)
        assert cleaned == "This is a test text"
    
    def test_clean_text_empty(self):
        """Test text cleaning with empty text."""
        text = ""
        cleaned = clean_text(text)
        assert cleaned == ""
    
    def test_clean_text_none(self):
        """Test text cleaning with None."""
        text = None
        cleaned = clean_text(text)
        assert cleaned == ""
    
    def test_clean_text_single_space(self):
        """Test text cleaning with single spaces."""
        text = "Single spaces are preserved"
        cleaned = clean_text(text)
        assert cleaned == "Single spaces are preserved"
    
    def test_clean_text_multiple_newlines(self):
        """Test text cleaning with multiple newlines."""
        text = "Line 1\n\n\nLine 2\n\nLine 3"
        cleaned = clean_text(text)
        assert cleaned == "Line 1 Line 2 Line 3"
    
    def test_extract_year_from_authors_valid(self):
        """Test year extraction from authors text."""
        authors_text = "John Doe, Jane Smith - 2023 - Journal of Testing"
        year = extract_year_from_authors(authors_text)
        assert year == "2023"
    
    def test_extract_year_from_authors_no_year(self):
        """Test year extraction when no year is present."""
        authors_text = "John Doe, Jane Smith - Journal of Testing"
        year = extract_year_from_authors(authors_text)
        assert year is None
    
    def test_extract_year_from_authors_empty(self):
        """Test year extraction from empty text."""
        year = extract_year_from_authors("")
        assert year is None
    
    def test_extract_year_from_authors_none(self):
        """Test year extraction from None."""
        year = extract_year_from_authors(None)
        assert year is None
    
    def test_extract_year_from_authors_19th_century(self):
        """Test year extraction from 19th century."""
        authors_text = "Author Name - 1899 - Old Journal"
        year = extract_year_from_authors(authors_text)
        assert year == "1899"
    
    def test_extract_year_from_authors_21st_century(self):
        """Test year extraction from 21st century."""
        authors_text = "Author Name - 2025 - Future Journal"
        year = extract_year_from_authors(authors_text)
        assert year == "2025"
    
    def test_extract_year_from_authors_multiple_years(self):
        """Test year extraction when multiple years are present."""
        authors_text = "Author Name - 2020-2023 - Journal"
        year = extract_year_from_authors(authors_text)
        assert year == "2020"  # Should get first year
    
    def test_extract_year_from_authors_year_in_title(self):
        """Test year extraction when year appears in title."""
        authors_text = "Author Name - Title with 2023 in it - Journal"
        year = extract_year_from_authors(authors_text)
        assert year == "2023"


class TestValidation:
    """Test validation utility functions."""
    
    def test_validate_citation_data_valid(self):
        """Test citation data validation with valid data."""
        valid_data = {
            'title': 'Test Paper Title',
            'authors': 'John Doe, Jane Smith',
            'abstract': 'This is a test abstract',
            'url': 'http://example.com',
            'source': 'Google Scholar'
        }
        assert validate_citation_data(valid_data) is True
    
    def test_validate_citation_data_invalid_title(self):
        """Test citation data validation with invalid title."""
        invalid_data = {
            'title': 'No title available',
            'authors': 'John Doe',
            'abstract': 'Test abstract',
            'url': 'http://example.com',
            'source': 'Google Scholar'
        }
        assert validate_citation_data(invalid_data) is False
    
    def test_validate_citation_data_missing_fields(self):
        """Test citation data validation with missing required fields."""
        invalid_data = {
            'title': 'Test Title',
            # Missing authors
            'abstract': 'Test abstract',
            'url': 'http://example.com'
        }
        assert validate_citation_data(invalid_data) is False
    
    def test_validate_citation_data_short_title(self):
        """Test citation data validation with title too short."""
        invalid_data = {
            'title': 'Hi',  # Too short
            'authors': 'John Doe',
            'abstract': 'Test abstract',
            'url': 'http://example.com',
            'source': 'Google Scholar'
        }
        assert validate_citation_data(invalid_data) is False
    
    def test_validate_citation_data_empty_dict(self):
        """Test citation data validation with empty dictionary."""
        assert validate_citation_data({}) is False
    
    def test_validate_citation_data_none(self):
        """Test citation data validation with None."""
        assert validate_citation_data(None) is False
    
    def test_validate_citation_data_minimal_valid(self):
        """Test citation data validation with minimal valid data."""
        minimal_data = {
            'title': 'Valid Title',
            'authors': 'Valid Author'
        }
        assert validate_citation_data(minimal_data) is True
    
    def test_validate_citation_data_title_edge_case(self):
        """Test citation data validation with title at minimum length."""
        edge_case_data = {
            'title': 'Ab',  # Exactly 2 characters (should fail)
            'authors': 'Valid Author'
        }
        assert validate_citation_data(edge_case_data) is False
        
        edge_case_data['title'] = 'Abc'  # Exactly 3 characters (should pass)
        assert validate_citation_data(edge_case_data) is True
