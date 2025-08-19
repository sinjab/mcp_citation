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
RATE_LIMIT_DELAY = 2.0  # seconds between requests
MAX_RETRIES = 3

# Supported citation styles
SUPPORTED_CITATION_STYLES = ['apa', 'mla', 'chicago']

# Supported search sources
SUPPORTED_SEARCH_SOURCES = ['google_scholar', 'pubmed', 'all']

# User agent for web requests - updated to more recent version
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# PubMed API configuration
PUBMED_BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
PUBMED_TOOL_NAME = "mcp_citation"
PUBMED_EMAIL = "citation@example.com"

# Validation ranges
YEAR_MIN = 1800
YEAR_MAX = 2030
QUERY_MIN_LENGTH = 1
QUERY_MAX_LENGTH = 500
RESULTS_MIN = 1
RESULTS_MAX = 50
