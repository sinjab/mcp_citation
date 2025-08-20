# MCP Citation Server 🚀

A **production-ready** Model Context Protocol (MCP) server for academic citation management and research automation. Provides comprehensive tools for searching academic sources, managing citations, and generating bibliographies.

## ✨ Features

### 🔍 Academic Search
- **Google Scholar**: Articles, theses, books, court opinions
- **PubMed**: Biomedical literature and life sciences research
- **Scopus**: Comprehensive scientific, technical, and medical literature
- **Advanced Filtering**: Author, year range, journal, and keyword filters
- **Multi-source Search**: Simultaneous search across sources

### 📝 Citation Management
- **Multiple Styles**: APA, MLA, Chicago, and custom formats
- **Automatic Formatting**: Intelligent citation generation
- **Bibliography Creation**: Batch process multiple articles
- **Data Validation**: Quality checks for completeness

### 👤 Author Profiles
- **Comprehensive Info**: Affiliation, research interests, citation counts
- **Publication Lists**: Recent publications with metrics
- **Google Scholar Integration**: Detailed profiles and statistics

## 🏗️ Architecture

```
src/mcp_citation/
├── models/           # Pydantic data models
├── search/           # Search implementations
│   ├── google_scholar.py  # Google Scholar search
│   ├── pubmed.py          # PubMed search
│   ├── scopus.py          # Scopus search
│   └── base.py            # Common search utilities
├── formatters/       # Citation formatting
├── tools/            # MCP tool wrappers
├── utils/            # Utility functions
├── resources/        # MCP resources
├── config.py         # Configuration settings
├── citation.py       # Core functionality facade
└── server.py         # FastMCP server
```

## 🛠️ MCP Tools

### Search Tools
- `search_google_scholar` - Basic Google Scholar search
- `advanced_scholar_search` - Advanced search with filters
- `search_pubmed` - PubMed biomedical literature search
- `search_scopus` - Scopus academic database search
- `advanced_scopus_search` - Advanced Scopus search with filters
- `scopus_paginated_search` - Comprehensive paginated Scopus search
- `search_multiple_sources` - Multi-source simultaneous search

### Citation Management
- `get_author_profile` - Retrieve detailed author information
- `format_citation_style` - Format citations in various styles
- `create_citation_bibliography` - Generate formatted bibliographies

## 🔧 Installation

### Prerequisites
- Python 3.11+
- uv package manager

### Setup
```bash
# Clone and setup
git clone <repository-url>
cd mcp_citation
uv sync

# Set up environment variables
cp config.example.env .env
# Edit .env with your API keys

# Verify installation
uv run pytest tests/ -v
```

### Environment Variables
Create a `.env` file with your API keys:

```bash
# Scopus API Configuration
SCOPUS_API_KEY=your_scopus_api_key_here

# MCP Citation Configuration
MCP_CITATION_MAX_SEARCH_RESULTS=20
MCP_CITATION_SEARCH_TIMEOUT=30
```

**Get your Scopus API key from**: [Elsevier Developer Portal](https://dev.elsevier.com/)

## 🚀 Usage

### Running the Server
```bash
# Development mode
uv run mcp dev src/mcp_citation/server.py

# Production mode
uv run python src/mcp_citation/server.py
```

### Basic Examples
```python
# Search Google Scholar
results = await search_google_scholar("machine learning", 10)

# Search Scopus
results = await search_scopus("artificial intelligence", 10)

# Advanced Scopus search with filters
results = await advanced_scopus_search(
    "deep learning",
    author="LeCun",
    year_range=(2020, 2024),
    journal="Nature",
    num_results=15
)

# Paginated Scopus search
results = await scopus_paginated_search("quantum computing", max_results=50)

# Format citation
citation = await format_citation_style(article_data, "apa")
```

## 🧪 Testing

### Test Structure
```
tests/
├── test_citation.py      # Core citation tests
├── test_scopus.py        # Scopus search tests
├── test_modules/         # Module-specific tests
└── conftest.py           # Test configuration
```

### Running Tests
```bash
# Run all tests
uv run pytest tests/ -v

# Run specific test file
uv run pytest tests/test_scopus.py -v

# Run with coverage
uv run pytest --cov=src/mcp_citation tests/
```

## 📚 Scopus Integration

### Features
- **Comprehensive Search**: Access to 90+ million records
- **Advanced Filtering**: Author, year range, journal, and field filters
- **Citation Metrics**: Citation counts and impact data
- **Structured Data**: Clean, parseable JSON responses
- **Rate Limiting**: Built-in API rate limiting and retry logic

### Search Capabilities
- **Basic Search**: Simple keyword-based queries
- **Advanced Search**: Complex queries with multiple filters
- **Paginated Search**: Retrieve large result sets efficiently
- **Field Selection**: Customize returned data fields

### Example Queries
```python
# Basic search
scopus_search("machine learning")

# Advanced search with filters
advanced_scopus_search(
    query="neural networks",
    author="Hinton",
    year_range=(2015, 2024),
    journal="Science"
)

# Paginated search for comprehensive results
scopus_paginated_search("artificial intelligence", max_results=100)
```

## 🔒 Security & Rate Limiting

- **API Key Management**: Secure environment variable storage
- **Rate Limiting**: Built-in delays between requests
- **Retry Logic**: Automatic retry with exponential backoff
- **Error Handling**: Graceful degradation on API failures
- **Session Management**: Efficient connection reuse

## 📊 Performance

- **Async Support**: Non-blocking operations with asyncio
- **Connection Pooling**: Reuse HTTP connections
- **Caching**: Intelligent result caching
- **Batch Processing**: Efficient multi-result retrieval
- **Timeout Management**: Configurable request timeouts

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- **Elsevier**: For providing the Scopus API
- **Google Scholar**: For academic search capabilities
- **PubMed**: For biomedical literature access
- **FastMCP**: For the excellent MCP framework
