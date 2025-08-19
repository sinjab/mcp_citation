"""
Tests for citation formatting functionality.

This module tests the citation formatting and bibliography generation.
"""

import pytest

from src.mcp_citation.formatters.citation import format_citation, create_bibliography


class TestCitationFormatting:
    """Test citation formatting functionality."""
    
    def test_format_citation_apa(self):
        """Test APA citation formatting."""
        article_data = {
            'title': 'Machine Learning Advances',
            'authors': 'John Doe, Jane Smith',
            'year': '2023',
            'url': 'http://example.com/paper'
        }
        
        citation = format_citation(article_data, 'apa')
        expected = "John Doe, Jane Smith. (2023). Machine Learning Advances. Retrieved from http://example.com/paper"
        assert citation == expected
    
    def test_format_citation_apa_no_url(self):
        """Test APA citation formatting without URL."""
        article_data = {
            'title': 'Machine Learning Advances',
            'authors': 'John Doe, Jane Smith',
            'year': '2023'
        }
        
        citation = format_citation(article_data, 'apa')
        expected = "John Doe, Jane Smith. (2023). Machine Learning Advances."
        assert citation == expected
    
    def test_format_citation_mla(self):
        """Test MLA citation formatting."""
        article_data = {
            'title': 'Machine Learning Advances',
            'authors': 'John Doe, Jane Smith',
            'year': '2023',
            'url': 'http://example.com/paper'
        }
        
        citation = format_citation(article_data, 'mla')
        expected = '"Machine Learning Advances." John Doe, Jane Smith. Web. 2023. <http://example.com/paper>.'
        assert citation == expected
    
    def test_format_citation_mla_no_url(self):
        """Test MLA citation formatting without URL."""
        article_data = {
            'title': 'Machine Learning Advances',
            'authors': 'John Doe, Jane Smith',
            'year': '2023'
        }
        
        citation = format_citation(article_data, 'mla')
        expected = '"Machine Learning Advances." John Doe, Jane Smith. 2023.'
        assert citation == expected
    
    def test_format_citation_chicago(self):
        """Test Chicago citation formatting."""
        article_data = {
            'title': 'Machine Learning Advances',
            'authors': 'John Doe, Jane Smith',
            'year': '2023',
            'url': 'http://example.com/paper'
        }
        
        citation = format_citation(article_data, 'chicago')
        expected = 'John Doe, Jane Smith. "Machine Learning Advances." 2023. http://example.com/paper.'
        assert citation == expected
    
    def test_format_citation_chicago_no_url(self):
        """Test Chicago citation formatting without URL."""
        article_data = {
            'title': 'Machine Learning Advances',
            'authors': 'John Doe, Jane Smith',
            'year': '2023'
        }
        
        citation = format_citation(article_data, 'chicago')
        expected = 'John Doe, Jane Smith. "Machine Learning Advances." 2023.'
        assert citation == expected
    
    def test_format_citation_default_style(self):
        """Test citation formatting with default style."""
        article_data = {
            'title': 'Machine Learning Advances',
            'authors': 'John Doe, Jane Smith',
            'year': '2023'
        }
        
        citation = format_citation(article_data)
        # Default style includes year and period
        expected = "John Doe, Jane Smith. (2023). Machine Learning Advances."
        assert citation == expected
    
    def test_format_citation_unknown_style(self):
        """Test citation formatting with unknown style."""
        article_data = {
            'title': 'Machine Learning Advances',
            'authors': 'John Doe, Jane Smith',
            'year': '2023'
        }
        
        citation = format_citation(article_data, 'unknown_style')
        expected = "John Doe, Jane Smith. Machine Learning Advances"
        assert citation == expected
    
    def test_format_citation_missing_fields(self):
        """Test citation formatting with missing fields."""
        article_data = {
            'title': 'Machine Learning Advances'
            # Missing authors and year
        }
        
        citation = format_citation(article_data, 'apa')
        expected = "Unknown Authors. (n.d.). Machine Learning Advances."
        assert citation == expected
    
    def test_format_citation_case_insensitive_style(self):
        """Test citation formatting with case-insensitive style."""
        article_data = {
            'title': 'Machine Learning Advances',
            'authors': 'John Doe, Jane Smith',
            'year': '2023'
        }
        
        citation_upper = format_citation(article_data, 'APA')
        citation_lower = format_citation(article_data, 'apa')
        assert citation_upper == citation_lower
    
    def test_format_citation_no_title_available(self):
        """Test citation formatting with 'No title available'."""
        article_data = {
            'title': 'No title available',
            'authors': 'John Doe, Jane Smith',
            'year': '2023'
        }
        
        citation = format_citation(article_data, 'apa')
        # The formatter doesn't replace "No title available" with "Unknown Title"
        expected = "John Doe, Jane Smith. (2023). No title available."
        assert citation == expected
    
    def test_format_citation_no_link_available(self):
        """Test citation formatting with 'No link available'."""
        article_data = {
            'title': 'Machine Learning Advances',
            'authors': 'John Doe, Jane Smith',
            'year': '2023',
            'url': 'No link available'
        }
        
        citation = format_citation(article_data, 'apa')
        expected = "John Doe, Jane Smith. (2023). Machine Learning Advances."
        assert citation == expected


class TestBibliographyGeneration:
    """Test bibliography generation functionality."""
    
    def test_create_bibliography_apa(self):
        """Test bibliography creation in APA style."""
        articles = [
            {
                'title': 'Paper 1',
                'authors': 'Author 1',
                'year': '2023',
                'url': 'http://example.com/paper1'
            },
            {
                'title': 'Paper 2',
                'authors': 'Author 2',
                'year': '2022',
                'url': 'http://example.com/paper2'
            }
        ]
        
        bibliography = create_bibliography(articles, 'apa')
        
        assert len(bibliography) == 2
        assert "Author 1. (2023). Paper 1. Retrieved from http://example.com/paper1" in bibliography
        assert "Author 2. (2022). Paper 2. Retrieved from http://example.com/paper2" in bibliography
    
    def test_create_bibliography_mla(self):
        """Test bibliography creation in MLA style."""
        articles = [
            {
                'title': 'Paper 1',
                'authors': 'Author 1',
                'year': '2023'
            }
        ]
        
        bibliography = create_bibliography(articles, 'mla')
        
        assert len(bibliography) == 1
        assert bibliography[0] == '"Paper 1." Author 1. 2023.'
    
    def test_create_bibliography_chicago(self):
        """Test bibliography creation in Chicago style."""
        articles = [
            {
                'title': 'Paper 1',
                'authors': 'Author 1',
                'year': '2023',
                'url': 'http://example.com/paper1'
            }
        ]
        
        bibliography = create_bibliography(articles, 'chicago')
        
        assert len(bibliography) == 1
        assert bibliography[0] == 'Author 1. "Paper 1." 2023. http://example.com/paper1.'
    
    def test_create_bibliography_empty_list(self):
        """Test bibliography creation with empty article list."""
        bibliography = create_bibliography([], 'apa')
        assert bibliography == []
    
    def test_create_bibliography_single_article(self):
        """Test bibliography creation with single article."""
        articles = [
            {
                'title': 'Single Paper',
                'authors': 'Single Author',
                'year': '2023'
            }
        ]
        
        bibliography = create_bibliography(articles, 'apa')
        
        assert len(bibliography) == 1
        assert bibliography[0] == "Single Author. (2023). Single Paper."
    
    def test_create_bibliography_mixed_data_quality(self):
        """Test bibliography creation with mixed data quality."""
        articles = [
            {
                'title': 'Good Paper',
                'authors': 'Good Author',
                'year': '2023',
                'url': 'http://example.com/good'
            },
            {
                'title': 'Incomplete Paper'
                # Missing authors and year
            }
        ]
        
        bibliography = create_bibliography(articles, 'apa')
        
        assert len(bibliography) == 2
        # Both should be formatted, even with missing data
        assert "Good Author. (2023). Good Paper. Retrieved from http://example.com/good" in bibliography
        assert "Unknown Authors. (n.d.). Incomplete Paper." in bibliography
    
    def test_create_bibliography_default_style(self):
        """Test bibliography creation with default style."""
        articles = [
            {
                'title': 'Test Paper',
                'authors': 'Test Author',
                'year': '2023'
            }
        ]
        
        bibliography = create_bibliography(articles)
        
        assert len(bibliography) == 1
        # Default style includes year and period
        assert bibliography[0] == "Test Author. (2023). Test Paper."
