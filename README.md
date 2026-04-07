# Policy Commitment Tracker

[![CI](https://github.com/phoenix-assistant/policy-commitment-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/phoenix-assistant/policy-commitment-tracker/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Git diff for AI company promises** — Track what labs committed to vs. what they actually shipped.

## Why This Exists

AI companies make public commitments that quietly change or go unfulfilled. There's no systematic way to track:
- When OpenAI's charter was edited
- How Anthropic's RSP has evolved
- What Google promised in their AI Principles vs. current practice

This tool provides:
- 📄 **Document Archive** — Every version of RSPs, charters, terms of service, safety commitments
- 🔍 **Visual Diff** — Side-by-side comparison showing additions, deletions, changes
- 🎯 **Commitment Extraction** — NLP to identify specific, falsifiable promises
- ⏱️ **Accountability Timeline** — "Promise made" → "Promise status" tracker
- 🔔 **Alert System** — Get notified when documents change
- 🔌 **Public API** — Structured data for journalists and researchers

## Quick Start

### Using Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/phoenix-assistant/policy-commitment-tracker.git
cd policy-commitment-tracker

# Start all services
docker-compose up -d

# Initialize database and seed with companies
docker-compose exec api python -m scraper.cli init
docker-compose exec api python -m scraper.cli seed

# Import historical data from Wayback Machine (optional, takes time)
docker-compose exec api python -m scraper.cli wayback --company openai
docker-compose exec api python -m scraper.cli wayback --company anthropic

# Scrape current versions
docker-compose exec api python -m scraper.cli scrape
```

Visit:
- **Web UI**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001 (minioadmin/minioadmin)

### Local Development

```bash
# Prerequisites: Python 3.11+, Node.js 20+, PostgreSQL, Redis

# Clone and setup
git clone https://github.com/phoenix-assistant/policy-commitment-tracker.git
cd policy-commitment-tracker

# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install Python packages
pip install -e packages/scraper[dev]
pip install -e packages/nlp[dev]
pip install -e packages/api[dev]

# Download spaCy model
python -m spacy download en_core_web_sm

# Setup environment
cp .env.example .env
# Edit .env with your database credentials

# Initialize database
python -m scraper.cli init
python -m scraper.cli seed

# Start API server
cd packages/api
uvicorn api.main:app --reload

# In another terminal, start frontend
cd packages/web
npm install
npm run dev
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Data Collection                          │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌──────────┐ │
│  │ Scheduled │  │ Wayback   │  │ Community │  │ Manual   │ │
│  │ Scraper   │  │ Import    │  │ Submissions│ │ Upload   │ │
│  └─────┬─────┘  └─────┬─────┘  └─────┬─────┘  └────┬─────┘ │
└────────┼──────────────┼──────────────┼─────────────┼────────┘
         │              │              │             │
         ▼              ▼              ▼             ▼
┌─────────────────────────────────────────────────────────────┐
│                Document Processing Pipeline                  │
│  - HTML → Clean text  - Diff generation  - Commitment NER   │
│  - Deduplication      - Change detection - Classification   │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              Database (Postgres + S3 storage)               │
│  Documents ──── Versions ──── Diffs ──── Commitments        │
└─────────────────────────┬───────────────────────────────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
    ┌──────────┐   ┌──────────┐   ┌──────────┐
    │ Public   │   │ API      │   │ Alert    │
    │ Website  │   │ (REST)   │   │ System   │
    │ (Next.js)│   │ (FastAPI)│   │ (Email)  │
    └──────────┘   └──────────┘   └──────────┘
```

## Project Structure

```
policy-commitment-tracker/
├── packages/
│   ├── scraper/          # Python: scraping, Wayback import, diff engine
│   │   └── src/scraper/
│   │       ├── cli.py        # CLI commands
│   │       ├── scraper.py    # Document fetching
│   │       ├── wayback.py    # Wayback Machine import
│   │       ├── diff.py       # Semantic diff engine
│   │       ├── models.py     # SQLAlchemy models
│   │       ├── database.py   # Database operations
│   │       ├── alerts.py     # Email/webhook alerts
│   │       ├── storage.py    # S3 storage
│   │       ├── tasks.py      # Celery background tasks
│   │       └── sources.py    # Document URL definitions
│   ├── nlp/              # Python: commitment extraction
│   │   └── src/nlp/
│   │       └── extractor.py  # spaCy-based commitment extraction
│   ├── api/              # Python: FastAPI backend
│   │   └── src/api/
│   │       ├── main.py       # FastAPI app
│   │       └── routes/       # API endpoints
│   └── web/              # TypeScript: Next.js frontend
│       └── src/
│           ├── app/          # Next.js pages
│           └── components/   # React components
├── docker-compose.yml    # Full stack deployment
├── Dockerfile.api        # API container
├── Dockerfile.web        # Frontend container
└── .github/workflows/    # CI/CD
```

## Companies Tracked

| Company | Documents |
|---------|-----------|
| OpenAI | Charter, Usage Policy, Terms of Use, Model Spec |
| Anthropic | RSP, Core Views, Usage Policy, Claude Character |
| Google DeepMind | AI Principles, Responsible AI Practices |
| Meta AI | Responsible AI, Llama License |
| Microsoft | Responsible AI Principles, Azure OpenAI Code of Conduct |
| xAI | Terms of Service |
| Mistral AI | Terms of Service |
| Cohere | Terms of Use, Usage Guidelines |
| Amazon (Bedrock) | Service Terms, Responsible AI Policy |
| Apple | ML Research, Privacy |

## API Reference

### Companies

```bash
# List all companies
GET /api/v1/companies

# Get company details
GET /api/v1/companies/{slug}

# Get company documents
GET /api/v1/companies/{slug}/documents
```

### Documents

```bash
# List documents
GET /api/v1/documents

# Get document with version history
GET /api/v1/documents/{company_slug}/{document_slug}

# Get specific version
GET /api/v1/documents/{company_slug}/{document_slug}/versions/{number}

# Get latest version
GET /api/v1/documents/{company_slug}/{document_slug}/latest
```

### Diffs

```bash
# List recent changes
GET /api/v1/diffs?min_significance=0.5

# Get diff details
GET /api/v1/diffs/{id}

# Compare two versions
GET /api/v1/diffs/compare/{company_slug}/{document_slug}?from=1&to=2
```

### Commitments

```bash
# List commitments
GET /api/v1/commitments?company_slug=openai&status=active

# Get commitment stats
GET /api/v1/commitments/stats

# Update commitment status
PATCH /api/v1/commitments/{id}/status
```

### Alerts

```bash
# Create alert
POST /api/v1/alerts
{
  "email": "user@example.com",
  "company_slug": "openai",
  "min_significance": 0.5
}

# List alerts
GET /api/v1/alerts

# Delete alert
DELETE /api/v1/alerts/{id}
```

## CLI Reference

```bash
# Initialize database
python -m scraper.cli init

# Seed companies and documents
python -m scraper.cli seed

# Scrape all documents
python -m scraper.cli scrape

# Scrape specific company
python -m scraper.cli scrape --company openai

# Import Wayback Machine history
python -m scraper.cli wayback --company anthropic --from-date 20200101

# List tracked sources
python -m scraper.cli list-sources
```

## Environment Variables

```bash
# Database
PCT_DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/policy_tracker

# Redis (for Celery)
PCT_REDIS_URL=redis://localhost:6379/0

# S3 Storage
PCT_S3_BUCKET=policy-tracker-snapshots
PCT_S3_ENDPOINT=http://localhost:9000  # For MinIO
PCT_AWS_ACCESS_KEY_ID=...
PCT_AWS_SECRET_ACCESS_KEY=...

# Email Alerts
PCT_SMTP_HOST=smtp.example.com
PCT_SMTP_PORT=587
PCT_SMTP_USER=...
PCT_SMTP_PASSWORD=...
PCT_ALERT_FROM_EMAIL=alerts@example.com
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest packages/*/tests`)
5. Run linting (`ruff check packages/*/src`)
6. Commit (`git commit -m 'Add amazing feature'`)
7. Push (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

- [Internet Archive Wayback Machine](https://archive.org/web/) for historical document access
- [spaCy](https://spacy.io/) for NLP capabilities
- [trafilatura](https://trafilatura.readthedocs.io/) for content extraction

---

**Built for accountability.** Track promises. Demand receipts.
