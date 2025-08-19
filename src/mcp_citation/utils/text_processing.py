"""
Text processing utilities for citation data.

This module contains functions for cleaning, normalizing, and extracting
information from text content in citation data.
"""

import re
from typing import Optional


def clean_text(text: str) -> str:
    """
    Clean and normalize text content.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace and normalize
    cleaned = re.sub(r'\s+', ' ', text.strip())
    return cleaned


def extract_year_from_authors(authors_text: str) -> Optional[str]:
    """
    Extract publication year from authors text.
    
    Args:
        authors_text: Text containing authors and publication info
        
    Returns:
        Publication year as string or None if not found
    """
    if not authors_text:
        return None
    
    # Look for 4-digit year patterns (18xx, 19xx, 20xx, 21xx)
    year_pattern = r'\b(18|19|20|21)\d{2}\b'
    match = re.search(year_pattern, authors_text)
    if match:
        return match.group()
    return None
