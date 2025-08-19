#!/usr/bin/env python3
"""
Test script to verify the MCP citation fixes work correctly.
"""

import asyncio
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from mcp_citation.search import google_scholar_search, pubmed_search, get_author_info
from mcp_citation.formatters import format_citation


async def test_pubmed():
    """Test PubMed search functionality"""
    print("Testing PubMed search...")
    try:
        results = pubmed_search("diabetes treatment", 2)
        print(f"PubMed results: {len(results)} found")
        for i, result in enumerate(results):
            print(f"  {i+1}. {result.get('title', 'No title')[:50]}...")
        return True
    except Exception as e:
        print(f"PubMed test failed: {e}")
        return False


async def test_google_scholar():
    """Test Google Scholar search functionality"""
    print("\nTesting Google Scholar search...")
    try:
        results = google_scholar_search("machine learning", 2)
        print(f"Google Scholar results: {len(results)} found")
        for i, result in enumerate(results):
            print(f"  {i+1}. {result.get('title', 'No title')[:50]}...")
        return len(results) > 0
    except Exception as e:
        print(f"Google Scholar test failed: {e}")
        return False


async def test_author_profile():
    """Test author profile functionality"""
    print("\nTesting author profile...")
    try:
        result = get_author_info("Geoffrey Hinton")
        if "error" in result:
            print(f"Author profile result: {result['error']}")
            return False
        else:
            print(f"Author profile found: {result.get('name', 'Unknown')}")
            return True
    except Exception as e:
        print(f"Author profile test failed: {e}")
        return False


async def test_citation_formatting():
    """Test citation formatting"""
    print("\nTesting citation formatting...")
    try:
        sample_article = {
            "title": "Test Article Title",
            "authors": "Smith, J. & Doe, A.",
            "year": "2023",
            "url": "https://example.com"
        }
        citation = format_citation(sample_article, "apa")
        print(f"APA citation: {citation}")
        return True
    except Exception as e:
        print(f"Citation formatting test failed: {e}")
        return False


async def main():
    """Run all tests"""
    print("Running MCP Citation Tests\n" + "="*40)
    
    tests = [
        test_pubmed(),
        test_google_scholar(),
        test_author_profile(),
        test_citation_formatting()
    ]
    
    results = await asyncio.gather(*tests, return_exceptions=True)
    
    success_count = sum(1 for r in results if r is True)
    total_tests = len(tests)
    
    print(f"\nTest Results: {success_count}/{total_tests} passed")
    
    if success_count == total_tests:
        print("✅ All tests passed!")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")


if __name__ == "__main__":
    asyncio.run(main())
