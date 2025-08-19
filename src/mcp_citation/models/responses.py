"""
Response models for citation operations.

This module contains Pydantic models for response data structures
returned by the citation server.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class CitationResult(BaseModel):
    """Citation search result"""
    title: str = Field(..., description="Article title")
    authors: str = Field(..., description="Author names")
    abstract: str = Field(default="", description="Article abstract")
    url: str = Field(default="", description="Article URL")
    source: str = Field(..., description="Source of the result")
    year: Optional[str] = Field(default=None, description="Publication year")
    pmid: Optional[str] = Field(default=None, description="PubMed ID (for PubMed results)")


class AuthorInfo(BaseModel):
    """Author information model"""
    name: str = Field(..., description="Author name")
    affiliation: str = Field(default="", description="Author affiliation")
    interests: List[str] = Field(default=[], description="Research interests")
    citedby: int = Field(default=0, description="Total citations")
    publications: List[Dict[str, Any]] = Field(default=[], description="Recent publications")
