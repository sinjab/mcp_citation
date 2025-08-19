"""
Test configuration and fixtures for MCP Citation tests

This module contains shared test configuration, fixtures, and utilities
used across the citation test suite.
"""

import pytest
from unittest.mock import MagicMock


@pytest.fixture
def mock_citation_context():
    """Create a mock MCP context for testing citation tools"""
    ctx = MagicMock()
    ctx.info = MagicMock()
    ctx.warning = MagicMock()
    ctx.error = MagicMock()
    ctx.debug = MagicMock()
    ctx.report_progress = MagicMock()
    return ctx


@pytest.fixture
def sample_article_data():
    """Sample article data for testing citation formatting"""
    return {
        'title': 'Test Article Title',
        'authors': 'John Doe, Jane Smith',
        'year': '2023',
        'url': 'https://example.com/article',
        'abstract': 'This is a test abstract for the article.',
        'source': 'Google Scholar'
    }


@pytest.fixture
def sample_search_results():
    """Sample search results for testing"""
    return [
        {
            'title': 'First Article',
            'authors': 'Author One, Author Two',
            'abstract': 'Abstract of first article',
            'url': 'https://example.com/first',
            'source': 'Google Scholar'
        },
        {
            'title': 'Second Article',
            'authors': 'Author Three',
            'abstract': 'Abstract of second article',
            'url': 'https://example.com/second',
            'source': 'Google Scholar'
        }
    ]


@pytest.fixture
def sample_author_info():
    """Sample author information for testing"""
    return {
        'name': 'Test Author',
        'affiliation': 'Test University',
        'interests': ['machine learning', 'artificial intelligence', 'data science'],
        'citedby': 1500,
        'publications': [
            {
                'title': 'Publication One',
                'year': '2022',
                'citations': 100
            },
            {
                'title': 'Publication Two',
                'year': '2021',
                'citations': 75
            }
        ]
    }
