# MCP Citation Server 🚀

A **production-ready** Model Context Protocol (MCP) server for academic citation management and research automation. This server provides comprehensive tools for searching academic sources, managing citations, and generating bibliographies.

## ✨ Features

### 🔍 Academic Search
- **Google Scholar Integration**: Search academic articles, theses, books, and court opinions
- **PubMed Support**: Biomedical literature and life sciences research
- **Advanced Filtering**: Author, year range, and keyword filters
- **Multi-source Search**: Search multiple academic sources simultaneously

### 📝 Citation Management
- **Multiple Citation Styles**: APA, MLA, Chicago, and custom formats
- **Automatic Formatting**: Intelligent citation generation from article data
- **Bibliography Creation**: Batch process multiple articles into formatted bibliographies
- **Data Validation**: Quality checks for citation completeness and accuracy

### 👤 Author Profiles
- **Comprehensive Information**: Affiliation, research interests, citation counts
- **Publication Lists**: Recent publications with citation metrics
- **Google Scholar Integration**: Detailed author profiles and statistics

### 🛡️ Robust Architecture
- **Rate Limiting**: Prevents API abuse and ensures reliable operation
- **Retry Mechanisms**: Automatic retry on network failures
- **Error Handling**: Comprehensive error handling and validation
- **Input Validation**: Pydantic models with strict validation rules

## 🏗️ Architecture

```
src/mcp_citation/
├── server.py        # FastMCP server with 7 citation tools
├── citation.py      # Core citation functionality and utilities
└── __init__.py      # Module exports
```

## 🛠️ MCP Tools

### Search Tools
- `search_google_scholar` - Basic Google Scholar search
- `advanced_scholar_search` - Advanced search with author/year filters
- `search_pubmed` - PubMed biomedical literature search
- `search_multiple_sources` - Multi-source simultaneous search

### Citation Management
- `get_author_profile` - Retrieve detailed author information
- `format_citation_style` - Format citations in various styles
- `create_citation_bibliography` - Generate formatted bibliographies

## 📚 Citation Styles Supported

- **APA** (American Psychological Association)
- **MLA** (Modern Language Association)
- **Chicago** Manual of Style
- **Custom formats** (extensible)

## 🔧 Installation

### Prerequisites
- Python 3.11+
- uv package manager

### Setup
```bash
# Clone the repository
git clone <repository-url>
cd mcp_citation

# Install dependencies
uv sync

# Verify installation
uv run pytest tests/ -v
```

## 🚀 Usage

### Running the Server
```bash
# Development mode
uv run mcp dev src/mcp_citation/server.py

# Production mode
uv run python src/mcp_citation/server.py
```

### Basic Search Example
```python
# Search Google Scholar
results = await search_google_scholar("machine learning", 10)

# Advanced search with filters
results = await advanced_scholar_search(
    "deep learning",
    author="Geoffrey Hinton",
    year_range=(2010, 2020),
    num_results=15
)

# PubMed search
results = await search_pubmed("cancer immunotherapy", 20)
```

### Citation Formatting
```python
# Format in APA style
citation = await format_citation_style(article_data, "apa")

# Create bibliography
bibliography = await create_citation_bibliography(articles, "mla")
```

## 🧪 Testing

### Run Tests
```bash
# All tests
uv run pytest tests/ -v

# With coverage
uv run pytest --cov=src/mcp_citation --cov-report=html
```

### Test Coverage
- **Overall Coverage**: 68%+
- **Test Count**: 10+ comprehensive tests
- **Areas Covered**: Search, formatting, validation, error handling

## 🌟 Key Enhancements

### Recent Improvements
- ✅ **PubMed Integration**: Full biomedical literature search
- ✅ **Enhanced Error Handling**: Comprehensive validation and error recovery
- ✅ **Rate Limiting**: Prevents API abuse with configurable delays
- ✅ **Data Quality**: Citation validation and text cleaning
- ✅ **Multi-source Search**: Simultaneous search across academic sources
- ✅ **Improved Testing**: Comprehensive test coverage with mocking

### Technical Improvements
- **Retry Mechanisms**: Automatic retry on network failures
- **Input Validation**: Pydantic models with strict validation
- **Text Processing**: Enhanced text cleaning and year extraction
- **Performance**: Optimized search algorithms and caching

## ⚙️ Configuration

### Environment Variables
```bash
# Search limits
export MCP_CITATION_MAX_SEARCH_RESULTS=20    # Maximum search results
export MCP_CITATION_SEARCH_TIMEOUT=30        # Search timeout in seconds

# Rate limiting
export MCP_CITATION_RATE_LIMIT_DELAY=1.0     # Delay between requests (seconds)
export MCP_CITATION_MAX_RETRIES=3            # Maximum retry attempts
```

### Rate Limiting
- **Google Scholar**: 1 second delay between requests
- **PubMed**: 1 second delay between requests
- **Configurable**: Adjustable delays and retry counts

## 🔍 Search Capabilities

### Google Scholar
- Academic articles, theses, books, court opinions
- Advanced filtering by author and year range
- Automatic year extraction from metadata
- Robust HTML parsing with BeautifulSoup

### PubMed
- Biomedical literature and life sciences
- Clinical studies and medical research
- Structured data via NCBI E-utilities API
- PubMed ID (PMID) tracking

## 📊 Data Quality Features

### Citation Validation
- Required field checking (title, authors)
- Title length validation
- Source attribution tracking
- Automatic data cleaning and normalization

### Text Processing
- Whitespace normalization
- Year extraction from author strings
- Abstract truncation and cleaning
- URL validation and formatting

## 🚨 Error Handling

### Network Errors
- Automatic retry on timeouts
- Rate limit detection and handling
- Graceful degradation on failures
- Comprehensive error logging

### Input Validation
- Query length and content validation
- Year range validation (1800-2030)
- Citation style validation
- Source type validation

## 🔧 Development

### Project Structure
```
mcp_citation/
├── src/mcp_citation/          # Source code
├── tests/                     # Test suite
├── examples/                  # Demo scripts
├── scripts/                   # Development utilities
└── docs/                      # Documentation
```

### Development Commands
```bash
# Run tests
uv run pytest tests/ -v

# Run demo
uv run python examples/demo_citation.py

# Check coverage
uv run pytest --cov=src/mcp_citation --cov-report=term-missing

# Development server
uv run mcp dev src/mcp_citation/server.py
```

## 📈 Performance

### Search Performance
- **Google Scholar**: ~2-5 seconds per search
- **PubMed**: ~3-8 seconds per search
- **Rate Limiting**: 1 second delay between requests
- **Caching**: Intelligent result caching and deduplication

### Scalability
- **Concurrent Requests**: Async/await architecture
- **Resource Management**: Efficient memory usage
- **Error Recovery**: Automatic retry and fallback
- **Load Balancing**: Rate limiting prevents overload

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Code Standards
- **Type Hints**: Full type annotation
- **Documentation**: Comprehensive docstrings
- **Testing**: 90%+ test coverage target
- **Error Handling**: Graceful error recovery
- **Performance**: Efficient algorithms and data structures

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Scholar**: Academic search capabilities
- **PubMed/NCBI**: Biomedical literature access
- **FastMCP**: MCP server framework
- **BeautifulSoup**: HTML parsing and extraction
- **Pydantic**: Data validation and serialization

## 📞 Support

For questions, issues, or contributions:
- Open an issue on GitHub
- Check the documentation
- Review the test examples
- Run the demo script

---

**MCP Citation Server** - Making academic research and citation management effortless! 🎓✨
