#!/usr/bin/env python3
"""
Demo script for Scopus search functionality.

This script demonstrates how to use the Scopus search features
including basic search, advanced search, and paginated search.
"""

import os
import sys
import asyncio
from dotenv import load_dotenv

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from mcp_citation.search.scopus import (
    scopus_search,
    advanced_scopus_search,
    scopus_paginated_search
)


def check_environment():
    """Check if the required environment variables are set"""
    load_dotenv()
    
    if not os.getenv("SCOPUS_API_KEY"):
        print("❌ CRITICAL: SCOPUS_API_KEY not found in environment variables.")
        print("   Please create a .env file with your Scopus API key:")
        print("   SCOPUS_API_KEY=your_api_key_here")
        print()
        print("   You can get a Scopus API key from:")
        print("   https://dev.elsevier.com/")
        return False
    
    print("✅ Scopus API key found in environment")
    return True


def demo_basic_search():
    """Demonstrate basic Scopus search"""
    print("\n🔍 Basic Scopus Search")
    print("=" * 50)
    
    query = "artificial intelligence machine learning"
    print(f"Query: {query}")
    
    try:
        results = scopus_search(query, num_results=5)
        
        if results:
            print(f"✅ Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"\n{i}. {result['title']}")
                print(f"   Authors: {result['authors']}")
                print(f"   Journal: {result['journal']}")
                print(f"   Date: {result['date']}")
                print(f"   Citations: {result['citations']}")
                print(f"   DOI: {result['doi']}")
        else:
            print("❌ No results found")
            
    except Exception as e:
        print(f"❌ Error in basic search: {str(e)}")


def demo_advanced_search():
    """Demonstrate advanced Scopus search with filters"""
    print("\n🔍 Advanced Scopus Search")
    print("=" * 50)
    
    query = "deep learning neural networks"
    author = "LeCun"
    year_range = (2020, 2024)
    journal = "Nature"
    
    print(f"Query: {query}")
    print(f"Author: {author}")
    print(f"Year Range: {year_range}")
    print(f"Journal: {journal}")
    
    try:
        results = advanced_scopus_search(
            query=query,
            author=author,
            year_range=year_range,
            journal=journal,
            num_results=5
        )
        
        if results:
            print(f"✅ Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"\n{i}. {result['title']}")
                print(f"   Authors: {result['authors']}")
                print(f"   Journal: {result['journal']}")
                print(f"   Date: {result['date']}")
                print(f"   Citations: {result['citations']}")
                print(f"   DOI: {result['doi']}")
                if 'filters' in result:
                    print(f"   Filters: {result['filters']}")
        else:
            print("❌ No results found")
            
    except Exception as e:
        print(f"❌ Error in advanced search: {str(e)}")


def demo_paginated_search():
    """Demonstrate paginated Scopus search"""
    print("\n🔍 Paginated Scopus Search")
    print("=" * 50)
    
    query = "quantum computing"
    max_results = 20
    
    print(f"Query: {query}")
    print(f"Max Results: {max_results}")
    
    try:
        results = scopus_paginated_search(query, max_results=max_results)
        
        if results:
            print(f"✅ Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"\n{i}. {result['title']}")
                print(f"   Authors: {result['authors']}")
                print(f"   Journal: {result['journal']}")
                print(f"   Date: {result['date']}")
                print(f"   Citations: {result['citations']}")
                print(f"   DOI: {result['doi']}")
        else:
            print("❌ No results found")
            
    except Exception as e:
        print(f"❌ Error in paginated search: {str(e)}")


def demo_error_handling():
    """Demonstrate error handling for invalid queries"""
    print("\n🔍 Error Handling Demo")
    print("=" * 50)
    
    # Test with empty query
    print("Testing empty query:")
    results = scopus_search("", num_results=5)
    if not results:
        print("✅ Correctly handled empty query")
    
    # Test with very long query
    print("\nTesting very long query:")
    long_query = "a" * 1000
    results = scopus_search(long_query, num_results=5)
    if not results:
        print("✅ Correctly handled very long query")
    
    # Test with invalid year range
    print("\nTesting invalid year range:")
    try:
        results = advanced_scopus_search(
            query="test",
            year_range=(2024, 2020),  # Invalid: end before start
            num_results=5
        )
        if not results:
            print("✅ Correctly handled invalid year range")
    except Exception as e:
        print(f"✅ Correctly handled invalid year range: {str(e)}")


def main():
    """Main demo function"""
    print("🚀 Scopus Search Demo")
    print("=" * 60)
    
    # Check environment
    if not check_environment():
        return
    
    print("\nStarting Scopus search demonstrations...")
    
    # Run demos
    demo_basic_search()
    demo_advanced_search()
    demo_paginated_search()
    demo_error_handling()
    
    print("\n✅ Demo completed successfully!")
    print("\nTo use Scopus search in your MCP Citation server:")
    print("1. Set SCOPUS_API_KEY in your environment")
    print("2. Import and use the Scopus search functions")
    print("3. The functions are already integrated into the MCP server")


if __name__ == "__main__":
    main()
