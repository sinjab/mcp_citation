"""
Citation help prompt for MCP server.

This module provides interactive guidance and help content
for citation operations.
"""


def get_citation_help() -> str:
    """Get interactive guidance for citation operations"""
    return """
# MCP Citation Server Help

## Available Tools

### Search Tools
- **search_google_scholar**: Basic Google Scholar search
- **advanced_scholar_search**: Advanced search with author/year filters
- **search_pubmed**: PubMed biomedical literature search
- **search_multiple_sources**: Search multiple sources simultaneously

### Citation Management
- **get_author_profile**: Get detailed author information
- **format_citation_style**: Format citations in APA, MLA, or Chicago style
- **create_citation_bibliography**: Generate formatted bibliographies

## Usage Examples

### Basic Search
```python
# Search for machine learning papers
results = await search_google_scholar("machine learning", 10)
```

### Advanced Search
```python
# Search for papers by specific author in year range
results = await advanced_scholar_search(
    "deep learning", 
    author="Geoffrey Hinton", 
    year_range=(2010, 2020), 
    num_results=15
)
```

### PubMed Search
```python
# Search for cancer research
results = await search_pubmed("cancer immunotherapy", 20)
```

### Citation Formatting
```python
# Format in APA style
citation = await format_citation_style(article_data, "apa")
```

## Citation Styles Supported
- **APA**: American Psychological Association
- **MLA**: Modern Language Association
- **Chicago**: Chicago Manual of Style

## Tips
- Use specific keywords for better results
- PubMed is specialized for biomedical research
- Google Scholar covers all academic disciplines
- Rate limiting is applied to prevent API abuse
"""
