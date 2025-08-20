"""
Request models for citation operations.

This module contains Pydantic models for validating incoming requests
to the citation server.
"""

from typing import Optional, List, Dict, Any, Tuple
from pydantic import BaseModel, Field, field_validator


class CitationSearchRequest(BaseModel):
    """Citation search request model"""
    query: str = Field(..., description="Search query", min_length=1, max_length=500)
    num_results: int = Field(default=5, description="Number of results to return", ge=1, le=50)
    source: str = Field(default="google_scholar", description="Search source")
    
    @field_validator('source')
    @classmethod
    def validate_source(cls, v):
        allowed_sources = ['google_scholar', 'pubmed', 'scopus', 'all']
        if v not in allowed_sources:
            raise ValueError(f'Source must be one of: {allowed_sources}')
        return v


class AdvancedSearchRequest(BaseModel):
    """Advanced search request with filters"""
    query: str = Field(..., description="Search query", min_length=1, max_length=500)
    author: Optional[str] = Field(default=None, description="Author name filter")
    year_range: Optional[Tuple[int, int]] = Field(default=None, description="Year range filter (start, end)")
    num_results: int = Field(default=5, description="Number of results", ge=1, le=50)
    
    @field_validator('year_range')
    @classmethod
    def validate_year_range(cls, v):
        if v is not None:
            if not isinstance(v, Tuple) or len(v) != 2:
                raise ValueError('Year range must be a tuple with 2 elements')
            start, end = v
            if not (isinstance(start, int) and isinstance(end, int) and 1800 <= start <= end <= 2030):
                raise ValueError('Invalid year range. Must be between 1800-2030')
        return v


class CitationFormatRequest(BaseModel):
    """Citation formatting request"""
    article_data: Dict[str, Any] = Field(..., description="Article data to format")
    style: str = Field(default="apa", description="Citation style (apa, mla, chicago)")
    
    @field_validator('style')
    @classmethod
    def validate_style(cls, v):
        allowed_styles = ['apa', 'mla', 'chicago']
        if v.lower() not in allowed_styles:
            raise ValueError(f'Style must be one of: {allowed_styles}')
        return v.lower()


class BibliographyRequest(BaseModel):
    """Bibliography creation request"""
    articles: List[Dict[str, Any]] = Field(..., description="List of articles")
    style: str = Field(default="apa", description="Citation style for bibliography")
    
    @field_validator('style')
    @classmethod
    def validate_style(cls, v):
        allowed_styles = ['apa', 'mla', 'chicago']
        if v.lower() not in allowed_styles:
            raise ValueError(f'Style must be one of: {allowed_styles}')
        return v.lower()
