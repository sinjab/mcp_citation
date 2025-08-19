"""
Citation sources resource for MCP server.

This module provides information about available citation sources
and their capabilities.
"""

from typing import List, Dict, Any


def list_citation_sources() -> List[Dict[str, Any]]:
    """List available citation sources and their capabilities"""
    return [
        {
            "name": "Google Scholar",
            "type": "academic_search",
            "capabilities": [
                "keyword_search",
                "advanced_search",
                "author_search",
                "citation_formatting"
            ],
            "description": "Comprehensive academic search engine for articles, theses, books, and court opinions"
        },
        {
            "name": "PubMed",
            "type": "biomedical_search",
            "capabilities": [
                "biomedical_literature",
                "medical_research",
                "scientific_articles",
                "clinical_studies"
            ],
            "description": "National Library of Medicine's database of biomedical literature"
        }
    ]
