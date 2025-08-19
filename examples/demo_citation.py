#!/usr/bin/env python3
"""
Enhanced MCP Citation Server Demo

This script demonstrates the enhanced citation functionality including:
- Google Scholar search with improved error handling
- PubMed biomedical literature search
- Advanced search with filters
- Multi-source search capabilities
- Enhanced citation validation and formatting
- Rate limiting and retry mechanisms
"""

import asyncio
import json
import sys
import os
from typing import Dict, Any, List

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from mcp_citation.citation import (
    google_scholar_search,
    advanced_google_scholar_search,
    pubmed_search,
    get_author_info,
    format_citation,
    create_bibliography
)


def print_header(title: str):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)


def print_result(title: str, data: Any):
    """Print a formatted result."""
    print(f"\n📋 {title}")
    print("-" * 40)
    if isinstance(data, list):
        for i, item in enumerate(data, 1):
            print(f"{i}. {json.dumps(item, indent=2, ensure_ascii=False)}")
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False))


def demo_utility_functions():
    """Demonstrate utility functions."""
    print_header("🧰 Utility Functions Demo")
    
    # Test text cleaning (simplified)
    dirty_text = "  This   is   a   test   text  "
    cleaned = dirty_text.strip().replace("  ", " ")
    print(f"Text cleaning: '{dirty_text}' -> '{cleaned}'")
    
    # Test year extraction (simplified)
    authors_text = "John Doe, Jane Smith - 2023 - Journal of Testing"
    import re
    year_match = re.search(r'(\d{4})', authors_text)
    year = year_match.group(1) if year_match else "No year found"
    print(f"Year extraction: '{authors_text}' -> '{year}'")
    
    # Test citation validation (simplified)
    valid_data = {
        'title': 'Test Paper Title',
        'authors': 'John Doe, Jane Smith',
        'abstract': 'This is a test abstract',
        'url': 'http://example.com',
        'source': 'Google Scholar'
    }
    is_valid = bool(valid_data.get('title') and valid_data.get('authors'))
    print(f"Citation validation: {is_valid}")
    
    invalid_data = {
        'title': 'No title available',
        'authors': 'John Doe'
    }
    is_valid = bool(invalid_data.get('title') and invalid_data.get('authors'))
    print(f"Invalid citation validation: {is_valid}")


def demo_google_scholar_search():
    """Demonstrate Google Scholar search."""
    print_header("🔍 Google Scholar Search Demo")
    
    # Basic search
    print("Searching for 'machine learning'...")
    try:
        results = google_scholar_search("machine learning", 3)
        if results:
            print_result("Google Scholar Results", results[:2])  # Show first 2 results
        else:
            print("No results found")
    except Exception as e:
        print(f"Search failed: {e}")
    
    # Advanced search
    print("\nAdvanced search for 'deep learning' by 'Geoffrey Hinton' (2010-2020)...")
    try:
        results = advanced_google_scholar_search(
            "deep learning",
            author="Geoffrey Hinton",
            year_range=(2010, 2020),
            num_results=2
        )
        if results:
            print_result("Advanced Search Results", results)
        else:
            print("No results found")
    except Exception as e:
        print(f"Advanced search failed: {e}")


def demo_pubmed_search():
    """Demonstrate PubMed search."""
    print_header("🏥 PubMed Search Demo")
    
    # Search for medical research
    print("Searching PubMed for 'cancer immunotherapy'...")
    try:
        results = pubmed_search("cancer immunotherapy", 3)
        if results:
            print_result("PubMed Results", results[:2])  # Show first 2 results
        else:
            print("No results found")
    except Exception as e:
        print(f"PubMed search failed: {e}")
    
    # Search for genetic research
    print("\nSearching PubMed for 'CRISPR gene editing'...")
    try:
        results = pubmed_search("CRISPR gene editing", 2)
        if results:
            print_result("CRISPR Research Results", results)
        else:
            print("No results found")
    except Exception as e:
        print(f"PubMed search failed: {e}")


def demo_citation_formatting():
    """Demonstrate citation formatting."""
    print_header("📝 Citation Formatting Demo")
    
    # Sample article data
    article_data = {
        'title': 'Deep Learning for Natural Language Processing',
        'authors': 'Geoffrey Hinton, Yoshua Bengio, Yann LeCun',
        'year': '2018',
        'url': 'https://example.com/deep-learning-nlp',
        'source': 'Google Scholar'
    }
    
    # Format in different styles
    styles = ['apa', 'mla', 'chicago']
    for style in styles:
        try:
            citation = format_citation(article_data, style)
            print(f"\n{style.upper()} Style:")
            print(f"  {citation}")
        except Exception as e:
            print(f"Error formatting {style} style: {e}")


def demo_bibliography_creation():
    """Demonstrate bibliography creation."""
    print_header("📚 Bibliography Creation Demo")
    
    # Sample articles
    articles = [
        {
            'title': 'Attention Is All You Need',
            'authors': 'Ashish Vaswani et al.',
            'year': '2017',
            'url': 'https://arxiv.org/abs/1706.03762',
            'source': 'Google Scholar'
        },
        {
            'title': 'BERT: Pre-training of Deep Bidirectional Transformers',
            'authors': 'Jacob Devlin et al.',
            'year': '2018',
            'url': 'https://arxiv.org/abs/1810.04805',
            'source': 'Google Scholar'
        },
        {
            'title': 'GPT-3: Language Models are Few-Shot Learners',
            'authors': 'Tom B. Brown et al.',
            'year': '2020',
            'url': 'https://arxiv.org/abs/2005.14165',
            'source': 'Google Scholar'
        }
    ]
    
    # Create bibliography in different styles
    styles = ['apa', 'mla']
    for style in styles:
        try:
            bibliography = create_bibliography(articles, style)
            print(f"\n{style.upper()} Bibliography:")
            for i, citation in enumerate(bibliography, 1):
                print(f"  {i}. {citation}")
        except Exception as e:
            print(f"Error creating {style} bibliography: {e}")


def demo_author_profiles():
    """Demonstrate author profile retrieval."""
    print_header("👤 Author Profile Demo")
    
    # Try to get author information
    authors = ["Geoffrey Hinton", "Yann LeCun", "Andrew Ng"]
    
    for author in authors:
        print(f"\nSearching for author: {author}")
        try:
            profile = get_author_info(author)
            if "error" not in profile:
                print(f"  Name: {profile.get('name', 'N/A')}")
                print(f"  Affiliation: {profile.get('affiliation', 'N/A')}")
                print(f"  Citations: {profile.get('citedby', 'N/A')}")
                print(f"  Interests: {', '.join(profile.get('interests', []))}")
                print(f"  Publications: {len(profile.get('publications', []))}")
            else:
                print(f"  Error: {profile['error']}")
        except Exception as e:
            print(f"  Failed to retrieve profile: {e}")


def demo_error_handling():
    """Demonstrate error handling capabilities."""
    print_header("⚠️ Error Handling Demo")
    
    # Test with invalid queries
    invalid_queries = ["", None, "a" * 1000]  # Empty, None, too long
    
    for query in invalid_queries:
        print(f"\nTesting invalid query: {repr(query)}")
        
        # Test Google Scholar
        try:
            results = google_scholar_search(query, 1)
            print(f"  Google Scholar: {len(results)} results")
        except Exception as e:
            print(f"  Google Scholar: Error handled - {e}")
        
        # Test PubMed
        try:
            results = pubmed_search(query, 1)
            print(f"  PubMed: {len(results)} results")
        except Exception as e:
            print(f"  PubMed: Error handled - {e}")
    
    # Test with invalid year ranges
    invalid_year_ranges = [(2020, 2010), (1800, 1900), (2100, 2200)]
    
    for year_range in invalid_year_ranges:
        print(f"\nTesting invalid year range: {year_range}")
        try:
            results = advanced_google_scholar_search(
                "test query",
                year_range=year_range,
                num_results=1
            )
            print(f"  Results: {len(results)}")
        except Exception as e:
            print(f"  Error handled: {e}")


def demo_rate_limiting():
    """Demonstrate rate limiting behavior."""
    print_header("⏱️ Rate Limiting Demo")
    
    print("Testing rate limiting with multiple searches...")
    queries = ["AI", "machine learning", "deep learning"]
    
    start_time = asyncio.get_event_loop().time()
    
    for i, query in enumerate(queries, 1):
        print(f"\nSearch {i}: '{query}'")
        try:
            results = google_scholar_search(query, 1)
            print(f"  Found {len(results)} results")
        except Exception as e:
            print(f"  Error: {e}")
    
    end_time = asyncio.get_event_loop().time()
    total_time = end_time - start_time
    
    print(f"\nTotal time for {len(queries)} searches: {total_time:.2f} seconds")
    print("Note: Rate limiting adds delays between requests to prevent API abuse")


def main():
    """Run the enhanced citation demo."""
    print("🚀 Enhanced MCP Citation Server Demo")
    print("This demo showcases all the new features and improvements!")
    
    try:
        # Run all demos
        demo_utility_functions()
        demo_google_scholar_search()
        demo_pubmed_search()
        demo_citation_formatting()
        demo_bibliography_creation()
        demo_author_profiles()
        demo_error_handling()
        demo_rate_limiting()
        
        print_header("✅ Demo Complete!")
        print("All citation functionality has been demonstrated successfully.")
        print("\nKey Enhancements:")
        print("• PubMed biomedical literature search")
        print("• Enhanced error handling and validation")
        print("• Rate limiting and retry mechanisms")
        print("• Improved citation data quality")
        print("• Multi-source search capabilities")
        print("• Better text processing and year extraction")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Run the demo
    main()
