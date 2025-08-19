"""
Main test file for MCP Citation Server.

This file now serves as a compatibility layer and imports tests from the modular structure.
For new tests, please add them to the appropriate module in tests/test_modules/.
"""

# Import all test modules to maintain backward compatibility
from tests.test_modules.test_models import *
from tests.test_modules.test_utils import *
from tests.test_modules.test_google_scholar import *
from tests.test_modules.test_pubmed import *
from tests.test_modules.test_formatters import *
from tests.test_modules.test_author import *
from tests.test_modules.test_config import *

# Legacy tests that need to be updated for the new structure
# These will be gradually migrated to the modular structure

import pytest
from unittest.mock import Mock, patch
from src.mcp_citation.search.base import _rate_limit
from src.mcp_citation.config import RATE_LIMIT_DELAY


class TestRateLimit:
    """Test rate limiting functionality."""
    
    @patch('src.mcp_citation.search.base.time.sleep')
    def test_rate_limit(self, mock_sleep):
        """Test rate limiting delay."""
        _rate_limit()
        mock_sleep.assert_called_once_with(RATE_LIMIT_DELAY)


# Note: All other tests have been moved to the modular structure.
# See tests/test_modules/ for the organized test files.
