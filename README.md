# BIA GS-13 1102 Acquisitions Officer AI Agent

## Overview

Production-grade AI agent system that acts as a GS-13 1102 Acquisitions Officer for the Bureau of Indian Affairs (BIA). The system guides users through the complete government acquisition lifecycle, generates required documentation, ensures regulatory compliance, and automates contracting workflows.

## Key Capabilities

- **Acquisition Action Intake**: Accept and classify procurement requirements
- **Automated Planning**: Generate Phase A acquisition packages (Market Research, IGCE, Acquisition Plans, SOW/PWS)
- **e-File Structure**: Create standardized folder hierarchies per BIA conventions
- **Document Generation**: Fill templates and AI-generate compliant content
- **Compliance Engine**: Buy Indian Act, FAR/DIAR validation, approval routing
- **Workflow Management**: Track acquisitions through lifecycle phases (A→B→C→D→E→F)
- **Professional Communications**: Draft emails following BIA standards

## Technology Stack

**Backend**:
- Python 3.11+ with FastAPI
- Anthropic Claude 3.5 Sonnet (LLM)
- LangChain (agent orchestration)
- LlamaIndex (RAG infrastructure)
- Pinecone (vector database)
- PostgreSQL + MongoDB
- Celery + Redis

**Frontend**:
- React 18 + Next.js 14
- TypeScript
- Tailwind CSS + shadcn/ui

**Infrastructure**:
- AWS Cloud (EC2/ECS, RDS, S3, CloudFront)
- GitHub Actions (CI/CD)

## Project Structure

```
bia-acquisition-agent/
├── backend/          # Python FastAPI backend
│   ├── src/
│   │   ├── agents/           # Multi-agent system
│   │   ├── knowledge/        # RAG and document processing
│   │   ├── generation/       # Document generation engine
│   │   ├── workflow/         # State machine and phase management
│   │   ├── compliance/       # Regulatory validation
│   │   ├── efile/            # e-File structure automation
│   │   ├── api/              # REST API endpoints
│   │   ├── models/           # Data models
│   │   └── database/         # Database connections
│   └── tests/
├── frontend/         # React/Next.js frontend
├── data/             # Documents and embeddings
├── scripts/          # Utility scripts
├── infrastructure/   # Terraform and Docker
└── docs/             # Documentation
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15
- Redis
- AWS Account
- Anthropic API Key
- Pinecone Account

### Installation

```bash
# Clone repository
cd bia-acquisition-agent

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install

# Configure environment
cp .env.example .env
# Edit .env with your API keys and configuration
```

### Environment Variables

Create `.env` file in project root:

```
# Anthropic
ANTHROPIC_API_KEY=your_api_key_here

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/bia_acquisitions
MONGODB_URI=mongodb://localhost:27017/bia_acquisitions

# Redis
REDIS_URL=redis://localhost:6379

# Pinecone
PINECONE_API_KEY=your_pinecone_key
PINECONE_ENVIRONMENT=your_environment
PINECONE_INDEX_NAME=bia-acquisitions

# AWS
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1
S3_BUCKET_NAME=bia-acquisition-documents

# Application
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### Running the Application

```bash
# Start backend
cd backend
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# Start frontend (in new terminal)
cd frontend
npm run dev
```

Access the application at `http://localhost:3000`

## Development Phases

### Phase 1: Foundation (Months 1-3) - **IN PROGRESS**
- ✅ Project structure created
- 🚧 Document processing pipeline
- 🚧 Vector database setup
- 🚧 RAG retrieval system
- 🚧 Template library

### Phase 2: Core Agents & Document Generation (Months 4-6)
- Master Acquisitions Officer Agent
- Planning Agent (Phase A)
- Document Generation Engine
- e-File Structure Generator
- Workflow State Machine

### Phase 3: Extended Agents & Compliance (Months 7-9)
- Solicitation, Award, Post-Award Agents
- Compliance Engine
- Communication Agent
- Checklist Management

### Phase 4: UI/UX & Reporting (Months 10-12)
- Production web UI
- Analytics and reporting
- Admin panel
- Performance optimization

### Phase 5: Testing & Deployment (Months 13-15)
- UAT with BIA contracting officers
- Security audit
- Documentation and training
- Production deployment

## Source Documents

The system indexes 1,060+ BIA acquisition documents from:
`/Users/AKCohen/Library/CloudStorage/Dropbox/1) Active Projects/Project Anvil/TEST_SITE/BIA/`

Key document categories:
- SOW/PWS Templates (17 types)
- Acquisition Plan Samples (11 examples)
- Justification Templates (6 types)
- Process Flow Charts
- Buy Indian Act Guidance
- Training Materials (76 webinars)

## Testing

```bash
# Run backend tests
cd backend
pytest tests/ -v

# Run frontend tests
cd frontend
npm test
```

## Documentation

- [Architecture Documentation](docs/architecture.md)
- [API Documentation](docs/api_documentation.md)
- [User Guide](docs/user_guide.md)
- [Deployment Guide](docs/deployment.md)

## Contributing

This is a government project. Contact the project lead for contribution guidelines.

## License

U.S. Government Work - See LICENSE file for details.

## Contact

For questions or support, contact the BIA Acquisitions IT team.

---

**Version**: 0.1.0 (Phase 1 Development)
**Last Updated**: January 2026
