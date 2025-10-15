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
   git clone https://github.com/leelou-ai/deep-research-app.git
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
   RECIPIENT_EMAIL_ADDRESS=your_email@example.com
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
├── main.py                    # Application entry point
├── pyproject.toml            # Project dependencies (uv)
├── requirements.txt          # Python dependencies
├── uv.lock                   # Lock file for dependencies
├── .env.example              # Environment variables template
├── .gitignore
├── conversations.db          # SQLite session storage
├── src/
│   └── deepresearch/
│       ├── __init__.py
│       ├── agent.py          # Main ResearchAgent orchestrator
│       ├── config.py         # Configuration management
│       ├── ui.py             # Gradio web interface
│       ├── research/
│       │   ├── analyst_agent.py   # Clarifying questions agent
│       │   ├── manager_agent.py   # Research manager agent
│       │   ├── planner_agent.py   # Research planning agent
│       │   ├── search_agent.py    # Web search agent
│       │   ├── writer_agent.py    # Report writing agent
│       │   └── email_agent.py     # Email sending agent
│       ├── email/            # Email module (empty placeholder)
│       ├── tools/            # Tools module (empty placeholder)
│       └── utils/            # Utilities module (empty placeholder)
└── tests/                    # Test directory (placeholder)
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

## 🧪 Testing

Run the test suite:
```bash
uv run pytest
```

Run tests with coverage:
```bash
uv run pytest --cov=deepresearch
```

## 🔒 Security

- Environment variables for sensitive credentials
- Email password encryption
- API key protection
- Input sanitization for research queries

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/leelou-ai/deep-research-app/issues)
- **Discussions**: [GitHub Discussions](https://github.com/leelou-ai/deep-research-app/discussions)

## 📊 Changelog

### v1.0.0 (Coming Soon)
- Initial release
- Basic research and email functionality
- OpenAI integration
- SMTP email support

---

**Built with ❤️ using OpenAI and Python**
