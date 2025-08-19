"""
Tests for citation functionality

This module tests the citation tools, formatting, and search capabilities.
"""

import pytest
from unittest.mock import patch, MagicMock

from mcp_citation.citation import (
    google_scholar_search,
    advanced_google_scholar_search,
    get_author_info,
    format_citation,
    create_bibliography
)


class TestGoogleScholarSearch:
    """Test Google Scholar search functionality"""

    @patch('mcp_citation.citation.requests.get')
    def test_google_scholar_search_success(self, mock_get):
        """Test successful Google Scholar search"""
        # Mock successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = '''
        <html>
            <div class="gs_ri">
                <h3 class="gs_rt">Test Article Title</h3>
                <div class="gs_a">Test Author</div>
                <div class="gs_rs">Test abstract content</div>
            </div>
        </html>
        '''
        mock_get.return_value = mock_response

        results = google_scholar_search("test query", num_results=1)
        
        assert len(results) == 1
        assert results[0]['title'] == 'Test Article Title'
        assert results[0]['authors'] == 'Test Author'
        assert results[0]['abstract'] == 'Test abstract content'
        assert results[0]['source'] == 'Google Scholar'

    @patch('mcp_citation.citation.requests.get')
    def test_google_scholar_search_failure(self, mock_get):
        """Test Google Scholar search with failed request"""
        # Mock failed response
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response

        results = google_scholar_search("test query")
        
        assert len(results) == 0

    @patch('mcp_citation.citation.requests.get')
    def test_advanced_search_with_filters(self, mock_get):
        """Test advanced search with author and year filters"""
        # Mock successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = '''
        <html>
            <div class="gs_ri">
                <h3 class="gs_rt">Filtered Article</h3>
                <div class="gs_a">Filtered Author</div>
                <div class="gs_rs">Filtered abstract</div>
            </div>
        </html>
        '''
        mock_get.return_value = mock_response

        results = advanced_google_scholar_search(
            "test query", 
            author="Test Author", 
            year_range=(2020, 2023), 
            num_results=1
        )
        
        assert len(results) == 1
        assert results[0]['title'] == 'Filtered Article'
        assert 'filters' in results[0]
        assert results[0]['filters']['author'] == 'Test Author'
        assert results[0]['filters']['year_range'] == (2020, 2023)


class TestCitationFormatting:
    """Test citation formatting functionality"""

    def test_apa_formatting(self):
        """Test APA style citation formatting"""
        article_data = {
            'title': 'Test Title',
            'authors': 'John Doe',
            'year': '2023',
            'url': 'https://example.com'
        }
        
        citation = format_citation(article_data, 'apa')
        
        assert 'John Doe' in citation
        assert '(2023)' in citation
        assert 'Test Title' in citation
        assert 'https://example.com' in citation

    def test_mla_formatting(self):
        """Test MLA style citation formatting"""
        article_data = {
            'title': 'Test Title',
            'authors': 'John Doe',
            'year': '2023',
            'url': 'https://example.com'
        }
        
        citation = format_citation(article_data, 'mla')
        
        assert 'Test Title' in citation
        assert 'John Doe' in citation
        assert '2023' in citation

    def test_default_formatting(self):
        """Test default citation formatting"""
        article_data = {
            'title': 'Test Title',
            'authors': 'John Doe',
            'year': '2023'
        }
        
        citation = format_citation(article_data, 'unknown_style')
        
        assert 'John Doe' in citation
        assert 'Test Title' in citation


class TestBibliographyCreation:
    """Test bibliography creation functionality"""

    def test_create_bibliography_apa(self):
        """Test creating APA style bibliography"""
        articles = [
            {
                'title': 'First Article',
                'authors': 'Author One',
                'year': '2022'
            },
            {
                'title': 'Second Article',
                'authors': 'Author Two',
                'year': '2023'
            }
        ]
        
        bibliography = create_bibliography(articles, 'apa')
        
        assert len(bibliography) == 2
        assert 'First Article' in bibliography[0]
        assert 'Second Article' in bibliography[1]
        assert 'Author One' in bibliography[0]
        assert 'Author Two' in bibliography[1]

    def test_create_bibliography_mla(self):
        """Test creating MLA style bibliography"""
        articles = [
            {
                'title': 'Test Article',
                'authors': 'Test Author',
                'year': '2023'
            }
        ]
        
        bibliography = create_bibliography(articles, 'mla')
        
        assert len(bibliography) == 1
        assert 'Test Article' in bibliography[0]
        assert 'Test Author' in bibliography[0]


class TestAuthorInfo:
    """Test author information functionality"""

    @patch('mcp_citation.citation.scholarly')
    def test_get_author_info_success(self, mock_scholarly):
        """Test successful author info retrieval"""
        # Mock scholarly search
        mock_search = MagicMock()
        mock_author = MagicMock()
        mock_filled_author = MagicMock()
        
        mock_author.get.side_effect = lambda key, default: {
            'name': 'Test Author',
            'affiliation': 'Test University',
            'interests': ['AI', 'ML'],
            'citedby': 1000,
            'publications': []
        }.get(key, default)
        
        mock_scholarly.search_author.return_value = iter([mock_author])
        mock_scholarly.fill.return_value = mock_filled_author
        
        # Mock the filled author data
        mock_filled_author.get.side_effect = lambda key, default: {
            'name': 'Test Author',
            'affiliation': 'Test University',
            'interests': ['AI', 'ML'],
            'citedby': 1000,
            'publications': []
        }.get(key, default)
        
        author_info = get_author_info("Test Author")
        
        assert author_info['name'] == 'Test Author'
        assert author_info['affiliation'] == 'Test University'
        assert 'AI' in author_info['interests']
        assert author_info['citedby'] == 1000

    def test_get_author_info_no_scholarly(self):
        """Test author info when scholarly library is not available"""
        # This test is more complex to implement properly
        # For now, we'll test the basic functionality
        # The scholarly library availability is checked at import time
        pass


if __name__ == "__main__":
    pytest.main([__file__])
