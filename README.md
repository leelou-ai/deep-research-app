# DeepResearch - Agentic AI Research Assistant

An intelligent AI agent that performs comprehensive research based on user queries and automatically delivers findings via email to specified recipients.

## Features

- **Intelligent Research**: Leverages OpenAI's advanced language models to conduct thorough research on any topic
- **Autonomous Operation**: Fully automated research pipeline from query to email delivery
- **Email Integration**: Automatically formats and sends research findings to specified recipients
- **Customizable Queries**: Supports complex research requests with specific parameters and focus areas
- **Professional Reporting**: Generates well-structured, comprehensive research reports

## Technology Stack

- **Language**: Python 3.8+
- **AI Framework**: OpenAI SDK
- **Package Manager**: uv (ultra-fast Python package installer and resolver)
- **Email Service**: SMTP integration using SendGrid for email delivery

## Prerequisites

- Python 3.8 or higher
- uv package manager
- OpenAI API key
- Email service credentials (Sendgrid API Key)

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/DeepResearch.git
   cd DeepResearch
   ```

2. **Install uv** (if not already installed)
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Initiate project environment**
    ```bash
    uv init --name deepresearch
    uv add --requirements requirements.txt
    ```

4. **Install dependencies**
   ```bash
   uv sync
   ```

5. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` file with your credentials:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   SENDGRID_API_KEY=your_sendgrid_api_key_here
   SENDER_EMAIL_ADDRESS=your_email@example.com
   RECEPIENT_EMAIL_ADDRESS=your_email@example.com
   ```

## 🚀 Quick Start

1. **Basic Usage**
   ```python
   from deepresearch import ResearchAgent
   
   # Initialize the agent
   agent = ResearchAgent()
   
   # Perform research and send email
   agent.research_and_send(
       query="Latest developments in quantum computing",
       recipient="recipient@example.com",
       subject="Quantum Computing Research Report"
   )
   ```

2. **Command Line Interface**
   ```bash
   uv run python -m deepresearch \
     --query "Climate change impact on agriculture" \
     --recipient "team@company.com" \
     --subject "Climate Research Report"
   ```

## 📁 Project Structure

```
DeepResearch/
├── README.md
├── pyproject.toml
├── .env.example
├── .gitignore
├── src/
│   └── deepresearch/
│       ├── __init__.py
│       ├── agent.py          # Main research agent
│       ├── research/
│       │   ├── __init__.py
│       │   ├── searcher.py   # Research logic
│       │   └── analyzer.py   # Content analysis
│       ├── email/
│       │   ├── __init__.py
│       │   └── sender.py     # Email functionality
│       └── utils/
│           ├── __init__.py
│           └── config.py     # Configuration management
├── tests/
│   ├── __init__.py
│   ├── test_agent.py
│   └── test_research.py
└── examples/
    ├── basic_usage.py
    └── advanced_research.py
```

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | Your OpenAI API key | Yes |
| `SMTP_SERVER` | SMTP server address | Yes |
| `SMTP_PORT` | SMTP server port | Yes |
| `EMAIL_ADDRESS` | Sender email address | Yes |
| `EMAIL_PASSWORD` | Email password/app password | Yes |
| `RESEARCH_DEPTH` | Research depth level (1-5) | No (default: 3) |
| `MAX_SOURCES` | Maximum sources to analyze | No (default: 10) |

### Research Parameters

```python
research_config = {
    "depth": 3,              # Research depth (1-5)
    "max_sources": 10,       # Maximum sources to analyze
    "include_citations": True, # Include source citations
    "format": "markdown",    # Output format (markdown, html, text)
    "language": "en"         # Research language
}
```

## 📊 Usage Examples

### Basic Research Query
```python
from deepresearch import ResearchAgent

agent = ResearchAgent()
result = agent.research(
    query="Artificial Intelligence trends in 2024",
    depth=3
)
```

### Advanced Research with Custom Parameters
```python
agent = ResearchAgent()
result = agent.research_and_send(
    query="Impact of renewable energy on global economy",
    recipient=["analyst@company.com", "ceo@company.com"],
    subject="Renewable Energy Economic Impact Analysis",
    config={
        "depth": 4,
        "max_sources": 15,
        "include_citations": True,
        "focus_areas": ["economic impact", "policy changes", "market trends"]
    }
)
```

### Batch Research
```python
queries = [
    "Machine learning in healthcare",
    "Blockchain adoption in finance",
    "Sustainable technology innovations"
]

for query in queries:
    agent.research_and_send(
        query=query,
        recipient="research@company.com",
        subject=f"Research Report: {query}"
    )
```

## 🧪 Testing

Run the test suite:
```bash
uv run pytest
```

Run tests with coverage:
```bash
uv run pytest --cov=deepresearch
```

## 📈 Performance

- **Research Speed**: 2-5 minutes per comprehensive report
- **Accuracy**: Leverages GPT-4 for high-quality analysis
- **Scalability**: Supports batch processing and concurrent requests
- **Rate Limiting**: Built-in OpenAI API rate limit handling

## 🔒 Security

- Environment variables for sensitive credentials
- Email password encryption
- API key protection
- Input sanitization for research queries

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: [Full documentation](https://deepresearch.readthedocs.io)
- **Issues**: [GitHub Issues](https://github.com/yourusername/DeepResearch/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/DeepResearch/discussions)

## 🗺️ Roadmap

- [ ] Web interface for research management
- [ ] Integration with additional AI models
- [ ] Advanced visualization of research findings
- [ ] Multi-language research support
- [ ] Research collaboration features
- [ ] API endpoint for external integrations

## 📊 Changelog

### v1.0.0 (Coming Soon)
- Initial release
- Basic research and email functionality
- OpenAI integration
- SMTP email support

---

**Built with ❤️ using OpenAI and Python**
