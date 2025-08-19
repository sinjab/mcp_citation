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
    
    required_fields = ['title', 'authors']
    for field in required_fields:
        if field not in data or not data[field] or data[field] == 'No title available':
            return False
    
    # Validate title length
    if len(data.get('title', '')) < 3:
        return False
    
    return True
