# MCP Citation Server 🚀

A **production-ready** Model Context Protocol (MCP) server for academic citation management and research automation. Provides comprehensive tools for searching academic sources, managing citations, and generating bibliographies.

## ✨ Features

### 🔍 Academic Search
- **Google Scholar**: Articles, theses, books, court opinions
- **PubMed**: Biomedical literature and life sciences research
- **Advanced Filtering**: Author, year range, and keyword filters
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

### Basic Examples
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

# Format citation
citation = await format_citation_style(article_data, "apa")
```

## 🧪 Testing

### Test Structure
```
tests/
├── test_citation.py              # Main compatibility file
└── test_modules/                 # Modular test files
    ├── test_models.py            # Data model tests
    ├── test_utils.py             # Utility function tests
    ├── test_google_scholar.py    # Google Scholar tests
    ├── test_pubmed.py            # PubMed tests
    ├── test_formatters.py        # Citation formatting tests
    ├── test_author.py            # Author profile tests
    └── test_config.py            # Configuration tests
```

### Run Tests
```bash
# All tests (219 total)
uv run pytest tests/ -v

# Specific module
uv run pytest tests/test_modules/test_models.py -v

# With coverage
uv run pytest --cov=src/mcp_citation --cov-report=html
```

### Test Coverage
- **Overall Coverage**: 58% (219 tests)
- **Areas Covered**: Models, search, formatting, validation, configuration

## ⚙️ Configuration

### Environment Variables
```bash
export MCP_CITATION_MAX_SEARCH_RESULTS=20    # Max results
export MCP_CITATION_SEARCH_TIMEOUT=30        # Timeout (seconds)
export MCP_CITATION_RATE_LIMIT_DELAY=1.0     # Request delay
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
├── tests/                     # Test suite (modular)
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
- **Async Architecture**: Concurrent request handling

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
4. Add tests to appropriate modules
5. Ensure all tests pass
6. Submit a pull request

### Code Standards
- **Type Hints**: Full type annotation
- **Documentation**: Comprehensive docstrings
- **Testing**: Add tests to relevant modules
- **Error Handling**: Graceful error recovery
- **Performance**: Efficient algorithms

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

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
