#!/usr/bin/env python3
"""
Demo script showing MCP Citation functionality

This script demonstrates how the MCP Citation server provides
academic search, citation formatting, and bibliography generation.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from mcp_citation.citation import (
    google_scholar_search,
    advanced_google_scholar_search,
    get_author_info,
    format_citation,
    create_bibliography
)


class DemoContext:
    """Mock MCP context for demo purposes."""

    async def info(self, message: str):
        print(f"ℹ️  INFO: {message}")

    async def warning(self, message: str):
        print(f"⚠️  WARNING: {message}")

    async def error(self, message: str):
        print(f"❌ ERROR: {message}")

    async def debug(self, message: str):
        print(f"🐛 DEBUG: {message}")

    async def report_progress(self, progress: float, message: str = ""):
        print(f"📊 Progress: {progress:.1f} - {message}")


async def demo_basic_search():
    """Demonstrate basic Google Scholar search."""
    print("🔍 Demo 1: Basic Google Scholar Search")
    print("=" * 50)
    
    query = "machine learning"
    print(f"Searching for: {query}")
    
    try:
        results = google_scholar_search(query, num_results=3)
        print(f"Found {len(results)} results:")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result['title']}")
            print(f"   Authors: {result['authors']}")
            print(f"   Source: {result['source']}")
            if result['abstract']:
                print(f"   Abstract: {result['abstract'][:100]}...")
        
        return results
        
    except Exception as e:
        print(f"Search failed: {e}")
        return []


async def demo_advanced_search():
    """Demonstrate advanced search with filters."""
    print("\n🔍 Demo 2: Advanced Search with Filters")
    print("=" * 50)
    
    query = "deep learning"
    author = "Yann LeCun"
    year_range = (2015, 2023)
    
    print(f"Advanced search: {query}")
    print(f"Author filter: {author}")
    print(f"Year range: {year_range[0]}-{year_range[1]}")
    
    try:
        results = advanced_google_scholar_search(
            query, author, year_range, num_results=3
        )
        print(f"Found {len(results)} filtered results:")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result['title']}")
            print(f"   Authors: {result['authors']}")
            print(f"   Filters applied: {result.get('filters', {})}")
        
        return results
        
    except Exception as e:
        print(f"Advanced search failed: {e}")
        return []


async def demo_author_profile():
    """Demonstrate author profile retrieval."""
    print("\n👤 Demo 3: Author Profile")
    print("=" * 50)
    
    author_name = "Geoffrey Hinton"
    print(f"Retrieving profile for: {author_name}")
    
    try:
        author_info = get_author_info(author_name)
        
        if "error" in author_info:
            print(f"Error: {author_info['error']}")
            return None
        
        print(f"Name: {author_info['name']}")
        print(f"Affiliation: {author_info['affiliation']}")
        print(f"Total Citations: {author_info['citedby']}")
        print(f"Research Interests: {', '.join(author_info['interests'][:5])}")
        
        print("\nRecent Publications:")
        for i, pub in enumerate(author_info['publications'][:3], 1):
            print(f"  {i}. {pub['title']} ({pub['year']}) - {pub['citations']} citations")
        
        return author_info
        
    except Exception as e:
        print(f"Author profile retrieval failed: {e}")
        return None


async def demo_citation_formatting():
    """Demonstrate citation formatting."""
    print("\n📝 Demo 4: Citation Formatting")
    print("=" * 50)
    
    # Sample article data
    article_data = {
        'title': 'Deep Learning',
        'authors': 'Yann LeCun, Yoshua Bengio, Geoffrey Hinton',
        'year': '2015',
        'url': 'https://www.nature.com/articles/nature14539'
    }
    
    print("Article data:")
    print(f"  Title: {article_data['title']}")
    print(f"  Authors: {article_data['authors']}")
    print(f"  Year: {article_data['year']}")
    
    # Format in different styles
    styles = ['apa', 'mla', 'chicago']
    
    for style in styles:
        try:
            citation = format_citation(article_data, style)
            print(f"\n{style.upper()} Style:")
            print(f"  {citation}")
        except Exception as e:
            print(f"  Error formatting {style}: {e}")


async def demo_bibliography():
    """Demonstrate bibliography creation."""
    print("\n📚 Demo 5: Bibliography Creation")
    print("=" * 50)
    
    # Sample articles
    articles = [
        {
            'title': 'Deep Learning',
            'authors': 'Yann LeCun, Yoshua Bengio, Geoffrey Hinton',
            'year': '2015'
        },
        {
            'title': 'Attention Is All You Need',
            'authors': 'Ashish Vaswani, Noam Shazeer, Niki Parmar',
            'year': '2017'
        },
        {
            'title': 'BERT: Pre-training of Deep Bidirectional Transformers',
            'authors': 'Jacob Devlin, Ming-Wei Chang, Kenton Lee',
            'year': '2018'
        }
    ]
    
    print(f"Creating bibliography for {len(articles)} articles")
    
    try:
        # Create in APA style
        apa_bib = create_bibliography(articles, "apa")
        print("\nAPA Style Bibliography:")
        for i, citation in enumerate(apa_bib, 1):
            print(f"  {i}. {citation}")
        
        # Create in MLA style
        mla_bib = create_bibliography(articles, "mla")
        print("\nMLA Style Bibliography:")
        for i, citation in enumerate(mla_bib, 1):
            print(f"  {i}. {citation}")
        
    except Exception as e:
        print(f"Bibliography creation failed: {e}")


async def main():
    """Run all citation demos."""
    print("🚀 MCP Citation Server Demo")
    print("=" * 50)
    print("This demo showcases the citation functionality:")
    print("• Academic search (Google Scholar)")
    print("• Author profile retrieval")
    print("• Citation formatting")
    print("• Bibliography generation")
    print("=" * 50)
    
    ctx = DemoContext()
    
    # Run demos
    await demo_basic_search()
    await demo_advanced_search()
    await demo_author_profile()
    await demo_citation_formatting()
    await demo_bibliography()
    
    print("\n" + "=" * 50)
    print("✅ Citation demo completed!")
    print("\nTo use these features:")
    print("1. Install dependencies: uv sync")
    print("2. Run: uv run mcp dev src/mcp_citation/server.py")
    print("3. Use the MCP citation tools in your client application")


if __name__ == "__main__":
    asyncio.run(main())
