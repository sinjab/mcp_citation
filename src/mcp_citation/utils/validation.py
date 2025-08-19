"""
Validation utilities for citation data.

This module contains functions for validating citation data
quality and completeness.
"""

from typing import Any, Dict


def validate_citation_data(data: Dict[str, Any]) -> bool:
    """
    Validate citation data for completeness and quality.
    
    Args:
        data: Citation data dictionary
        
    Returns:
        True if data is valid, False otherwise
    """
    if not data:
        return False
    
    # At minimum, we need a title
    title = data.get('title', '')
    if not title or title in ['No title available', 'Unknown Title'] or len(title.strip()) < 3:
        return False
    
    # We should have some author information, but be flexible for edge cases
    authors = data.get('authors', '')
    if not authors or authors in ['Unknown Authors'] or len(authors.strip()) < 2:
        # Allow "No authors available" as it's a valid parsed state
        if authors != 'No authors available':
            return False
    
    return True
