"""
Configuration settings for MCP Citation Server.

This module contains all configuration constants, environment variables,
and server settings used throughout the citation system.
"""

import os
from typing import List

# Server configuration
MAX_SEARCH_RESULTS = int(os.getenv("MCP_CITATION_MAX_SEARCH_RESULTS", "20"))
SEARCH_TIMEOUT = int(os.getenv("MCP_CITATION_SEARCH_TIMEOUT", "30"))

# Rate limiting configuration - increased delay to avoid detection
RATE_LIMIT_DELAY = 3.0  # seconds between requests (increased)
MAX_RETRIES = 2  # reduced retries to avoid being flagged

# Supported citation styles
SUPPORTED_CITATION_STYLES = ['apa', 'mla', 'chicago']

# Supported search sources
SUPPORTED_SEARCH_SOURCES = ['google_scholar', 'pubmed', 'scopus', 'all']

# User agent for web requests - use a more common user agent
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# PubMed API configuration
PUBMED_BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
PUBMED_TOOL_NAME = "mcp_citation"
PUBMED_EMAIL = "citation@example.com"

# Scopus API configuration
SCOPUS_BASE_URL = "https://api.elsevier.com/content/search/scopus"
SCOPUS_API_KEY = os.getenv("SCOPUS_API_KEY")
SCOPUS_DEFAULT_FIELDS = 'dc:title,prism:publicationName,citedby-count,dc:creator,prism:coverDate,prism:doi,eid'

# Validation ranges
YEAR_MIN = 1800
YEAR_MAX = 2030
QUERY_MIN_LENGTH = 1
QUERY_MAX_LENGTH = 500
RESULTS_MIN = 1
RESULTS_MAX = 50
