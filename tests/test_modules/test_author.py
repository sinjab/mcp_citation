"""
Tests for author search functionality.

This module tests the author profile retrieval from Google Scholar.
"""

import pytest
from unittest.mock import Mock, patch

from src.mcp_citation.search.author import get_author_info


class TestAuthorInfo:
    """Test author information retrieval."""
    
    @patch('src.mcp_citation.search.author.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.search.author.scholarly')
    def test_get_author_info_success(self, mock_scholarly):
        """Test successful author info retrieval."""
        # Mock scholarly search
        mock_search = Mock()
        mock_search.__next__ = Mock(return_value={'name': 'John Doe'})
        mock_scholarly.search_author.return_value = mock_search
        
        # Mock scholarly fill
        mock_filled_author = {
            'name': 'John Doe',
            'affiliation': 'University of Testing',
            'interests': ['machine learning', 'AI'],
            'citedby': 150,
            'publications': [
                {
                    'bib': {'title': 'Paper 1', 'pub_year': '2023'},
                    'num_citations': 50
                },
                {
                    'bib': {'title': 'Paper 2', 'pub_year': '2022'},
                    'num_citations': 100
                }
            ]
        }
        mock_scholarly.fill.return_value = mock_filled_author
        
        result = get_author_info("John Doe")
        
        assert result['name'] == "John Doe"
        assert result['affiliation'] == "University of Testing"
        assert result['interests'] == ["machine learning", "AI"]
        assert result['citedby'] == 150
        assert len(result['publications']) == 2
        assert result['publications'][0]['title'] == "Paper 1"
        assert result['publications'][0]['year'] == "2023"
        assert result['publications'][0]['citations'] == 50
    
    @patch('src.mcp_citation.search.author.SCHOLARLY_AVAILABLE', False)
    def test_get_author_info_library_unavailable(self):
        """Test author info when scholarly library is unavailable."""
        result = get_author_info("John Doe")
        assert "error" in result
        assert "scholarly library not available" in result['error']
    
    @patch('src.mcp_citation.search.author.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.search.author.scholarly')
    def test_get_author_info_exception(self, mock_scholarly):
        """Test author info retrieval with exception."""
        mock_scholarly.search_author.side_effect = Exception("Search failed")
        
        result = get_author_info("John Doe")
        assert "error" in result
        assert "An error occurred while retrieving author information" in result['error']
    
    @patch('src.mcp_citation.search.author.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.search.author.scholarly')
    def test_get_author_info_missing_data(self, mock_scholarly):
        """Test author info retrieval with missing data."""
        # Mock scholarly search
        mock_search = Mock()
        mock_search.__next__ = Mock(return_value={'name': 'John Doe'})
        mock_scholarly.search_author.return_value = mock_search
        
        # Mock scholarly fill with missing data
        mock_filled_author = {
            'name': 'John Doe'
            # Missing other fields
        }
        mock_scholarly.fill.return_value = mock_filled_author
        
        result = get_author_info("John Doe")
        
        assert result['name'] == "John Doe"
        assert result['affiliation'] == "N/A"
        assert result['interests'] == []
        assert result['citedby'] == 0
        assert result['publications'] == []
    
    @patch('src.mcp_citation.search.author.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.search.author.scholarly')
    def test_get_author_info_publications_limit(self, mock_scholarly):
        """Test that publications are limited to top 5."""
        # Mock scholarly search
        mock_search = Mock()
        mock_search.__next__ = Mock(return_value={'name': 'John Doe'})
        mock_scholarly.search_author.return_value = mock_search
        
        # Mock scholarly fill with many publications
        mock_filled_author = {
            'name': 'John Doe',
            'affiliation': 'University of Testing',
            'interests': [],
            'citedby': 0,
            'publications': [
                {
                    'bib': {'title': f'Paper {i}', 'pub_year': str(2023 - i)},
                    'num_citations': 100 - i * 10
                }
                for i in range(10)  # 10 publications
            ]
        }
        mock_scholarly.fill.return_value = mock_filled_author
        
        result = get_author_info("John Doe")
        
        # Should only return top 5 publications
        assert len(result['publications']) == 5
        assert result['publications'][0]['title'] == "Paper 0"
        assert result['publications'][4]['title'] == "Paper 4"
    
    @patch('src.mcp_citation.search.author.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.search.author.scholarly')
    def test_get_author_info_empty_publications(self, mock_scholarly):
        """Test author info with empty publications list."""
        # Mock scholarly search
        mock_search = Mock()
        mock_search.__next__ = Mock(return_value={'name': 'John Doe'})
        mock_scholarly.search_author.return_value = mock_search
        
        # Mock scholarly fill with empty publications
        mock_filled_author = {
            'name': 'John Doe',
            'affiliation': 'University of Testing',
            'interests': [],
            'citedby': 0,
            'publications': []
        }
        mock_scholarly.fill.return_value = mock_filled_author
        
        result = get_author_info("John Doe")
        
        assert result['publications'] == []
    
    @patch('src.mcp_citation.search.author.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.search.author.scholarly')
    def test_get_author_info_publication_missing_bib(self, mock_scholarly):
        """Test author info with publications missing bib data."""
        # Mock scholarly search
        mock_search = Mock()
        mock_search.__next__ = Mock(return_value={'name': 'John Doe'})
        mock_scholarly.search_author.return_value = mock_search
        
        # Mock scholarly fill with incomplete publication data
        mock_filled_author = {
            'name': 'John Doe',
            'affiliation': 'University of Testing',
            'interests': [],
            'citedby': 0,
            'publications': [
                {
                    # Missing bib data
                    'num_citations': 50
                }
            ]
        }
        mock_scholarly.fill.return_value = mock_filled_author
        
        result = get_author_info("John Doe")
        
        assert len(result['publications']) == 1
        assert result['publications'][0]['title'] == "N/A"
        assert result['publications'][0]['year'] == "N/A"
        assert result['publications'][0]['citations'] == 50
    
    @patch('src.mcp_citation.search.author.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.search.author.scholarly')
    def test_get_author_info_publication_missing_citations(self, mock_scholarly):
        """Test author info with publications missing citation data."""
        # Mock scholarly search
        mock_search = Mock()
        mock_search.__next__ = Mock(return_value={'name': 'John Doe'})
        mock_scholarly.search_author.return_value = mock_search
        
        # Mock scholarly fill with incomplete publication data
        mock_filled_author = {
            'name': 'John Doe',
            'affiliation': 'University of Testing',
            'interests': [],
            'citedby': 0,
            'publications': [
                {
                    'bib': {'title': 'Test Paper', 'pub_year': '2023'}
                    # Missing num_citations
                }
            ]
        }
        mock_scholarly.fill.return_value = mock_filled_author
        
        result = get_author_info("John Doe")
        
        assert len(result['publications']) == 1
        assert result['publications'][0]['title'] == "Test Paper"
        assert result['publications'][0]['year'] == "2023"
        assert result['publications'][0]['citations'] == 0
    
    @patch('src.mcp_citation.search.author.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.search.author.scholarly')
    def test_get_author_info_search_fails(self, mock_scholarly):
        """Test author info when search fails."""
        mock_scholarly.search_author.side_effect = Exception("Search failed")
        
        result = get_author_info("John Doe")
        assert "error" in result
        assert "Search failed" in result['error']
    
    @patch('src.mcp_citation.search.author.SCHOLARLY_AVAILABLE', True)
    @patch('src.mcp_citation.search.author.scholarly')
    def test_get_author_info_fill_fails(self, mock_scholarly):
        """Test author info when fill operation fails."""
        # Mock successful search
        mock_search = Mock()
        mock_search.__next__ = Mock(return_value={'name': 'John Doe'})
        mock_scholarly.search_author.return_value = mock_search
        
        # Mock failed fill
        mock_scholarly.fill.side_effect = Exception("Fill failed")
        
        result = get_author_info("John Doe")
        assert "error" in result
        assert "Fill failed" in result['error']
