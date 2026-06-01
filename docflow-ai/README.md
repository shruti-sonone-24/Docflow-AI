# DocFlow AI — Intelligent Document Processing & Workflow Automation

An enterprise-grade platform that combines **Generative AI** for document understanding with **Agentic AI** for autonomous workflow decisions. Built as a full-stack application demonstrating production-ready patterns for AI-powered business process automation.

## The Problem

Organizations process thousands of documents daily — invoices, contracts, support tickets, reports — each requiring classification, data extraction, routing to the right team, and a response. Manual processing is slow, error-prone, and doesn't scale. Existing rule-based automation breaks down when document formats vary or edge cases appear.

## The Solution

DocFlow AI replaces rigid rule-based pipelines with a multi-agent AI system that:

1. **Classifies** documents into categories with confidence scores
2. **Extracts** structured data adapted to each document type
3. **Routes** documents autonomously using an agentic decision-maker
4. **Generates** appropriate responses, summaries, and action items

The key differentiator is the **Router Agent** — rather than following a fixed decision tree, it evaluates document context holistically and makes autonomous decisions about department routing, urgency, escalation, and which automated actions to trigger. This is Agentic AI: the system reasons about what to do, not just what the document says.

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Frontend (Next.js)                │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │  Login   │  │  Dashboard   │  │  Documents    │  │
│  │  Page    │  │  (Stats/KPI) │  │  (CRUD + AI)  │  │
│  └──────────┘  └──────────────┘  └───────────────┘  │
└────────────────────────┬────────────────────────────┘
                         │ REST API
┌────────────────────────┴────────────────────────────┐
│                 Backend (FastAPI)                     │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │  Auth    │  │  Documents   │  │  Workflows    │  │
│  │  (JWT)   │  │  Router      │  │  Router       │  │
│  └──────────┘  └──────┬───────┘  └───────────────┘  │
│                       │                              │
│  ┌────────────────────┴──────────────────────────┐  │
│  │          Workflow Orchestrator                  │  │
│  │  ┌────────────┐ ┌───────────┐ ┌────────────┐  │  │
│  │  │ Classifier │→│ Extractor │→│  Router    │  │  │
│  │  │   Agent    │ │   Agent   │ │  Agent     │──│──│→ Agentic Decision
│  │  └────────────┘ └───────────┘ └────────────┘  │  │
│  │                                ┌────────────┐  │  │
│  │                                │ Responder  │  │  │
│  │                                │   Agent    │  │  │
│  │                                └────────────┘  │  │
│  └───────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────┘
                         │
          ┌──────────────┼──────────────┐
          │              │              │
     ┌────┴────┐   ┌────┴────┐   ┌────┴────┐
     │ Postgres │   │  Redis  │   │ Claude  │
     │   (DB)   │   │ (Cache) │   │  (AI)   │
     └─────────┘   └─────────┘   └─────────┘
```

### Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Next.js 15, React 19, TypeScript, Tailwind CSS | Responsive SPA with SSR capability |
| Backend | FastAPI, Python 3.12, SQLAlchemy 2.0 | Async REST API with type safety |
| AI | Anthropic Claude API, Custom Agent Framework | Document understanding + agentic decisions |
| Database | PostgreSQL 16, Alembic | Relational storage with migrations |
| Cache | Redis 7 | Session and result caching |
| Infrastructure | Docker Compose | Single-command deployment |

---

## AI Agent Pipeline — How It Works

### Stage 1: Classifier Agent (Generative AI)

The Classifier analyzes raw document text and outputs:
- **Category**: invoice, contract, support_ticket, report, memo, policy, correspondence
- **Priority**: critical, high, medium, low
- **Confidence score**: 0.0 to 1.0
- **Reasoning**: Natural language explanation of the classification

This demonstrates generative AI's ability to understand unstructured text and produce structured outputs — a fundamental skill in enterprise AI applications.

### Stage 2: Extractor Agent (Generative AI)

The Extractor adapts its extraction schema based on the Classifier's output. An invoice triggers extraction of vendor, line items, and payment terms; a contract triggers extraction of parties, key terms, and obligations. This adaptive behavior shows how AI pipelines can be context-aware rather than one-size-fits-all.

### Stage 3: Router Agent (Agentic AI)

This is the core agentic component. The Router receives all prior context and makes autonomous decisions:

- **Which department** should handle this document
- **What action** is required (review, approve, respond, escalate)
- **How urgent** the response needs to be
- **Whether human review is needed** (based on confidence thresholds, document value, compliance requirements)
- **Which automated actions** to trigger (acknowledgment emails, task creation, compliance flags)

The Router doesn't follow a decision tree — it reasons about the document in context. A $50,000 invoice from a new vendor gets different treatment than a routine $500 office supply order, even though both are "invoices." This is what makes it agentic: it exercises judgment, not just pattern matching.

### Stage 4: Responder Agent (Generative AI)

The Responder generates human-ready output based on the full pipeline context: a professional acknowledgment for a support ticket, a clause-by-clause analysis for a contract, a processing summary for an invoice. The tone adapts to the context — empathetic for customer complaints, formal for legal documents, urgent for critical issues.

### Orchestrator

The `WorkflowOrchestrator` manages the pipeline execution, handles errors, tracks timing and costs per step, and maintains a complete audit trail. Every agent invocation is logged as a `WorkflowStep` with input/output data, enabling pipeline observability.

---

## Project Setup

### Prerequisites

- Docker and Docker Compose (recommended)
- Or: Python 3.12+, Node.js 22+, PostgreSQL 16, Redis 7
- An Anthropic API key (get one at [console.anthropic.com](https://console.anthropic.com))

### Quick Start with Docker

```bash
# Clone the repository
git clone <repository-url>
cd docflow-ai

# Configure environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# Start all services
docker compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API docs: http://localhost:8000/docs
```

### Manual Setup

**Backend:**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Start PostgreSQL and Redis (locally or via Docker)
# Update DATABASE_URL and REDIS_URL in .env if needed

uvicorn app.main:app --reload --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

### Running Tests

```bash
cd backend
pip install aiosqlite  # Required for test SQLite backend
pytest -v
```

Tests use an in-memory SQLite database, so no PostgreSQL is needed for testing. The test suite covers:

- **Authentication**: registration, login, token validation, duplicate prevention
- **Documents**: CRUD operations, pagination, authorization
- **AI Agents**: Response parsing, error handling, fallback behavior

---

## API Reference

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Create account and receive JWT |
| POST | `/api/v1/auth/login` | Authenticate and receive JWT |
| GET | `/api/v1/auth/me` | Get current user profile |

### Documents

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/documents/` | Upload a new document |
| GET | `/api/v1/documents/` | List documents (paginated, filterable) |
| GET | `/api/v1/documents/{id}` | Get document details |
| PATCH | `/api/v1/documents/{id}` | Update document metadata |
| POST | `/api/v1/documents/{id}/process` | Trigger AI processing pipeline |

### Workflows

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/workflows/{id}` | Get workflow run details with steps |
| GET | `/api/v1/workflows/document/{id}` | Get all workflow runs for a document |

### Dashboard

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/dashboard/stats` | Aggregate statistics and KPIs |

### Example: Process a Document

```bash
# Register
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"demo123","full_name":"Demo User","role":"analyst"}' \
  | jq -r '.access_token')

# Upload a document
DOC_ID=$(curl -s -X POST http://localhost:8000/api/v1/documents/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Invoice from Acme Corp",
    "raw_content": "INVOICE #2024-001\nFrom: Acme Corporation\nTo: Widget Inc.\nDate: 2024-12-15\n\nItems:\n1. Cloud Hosting (Annual) - $24,000\n2. Premium Support Package - $6,000\n3. Data Migration Service - $3,500\n\nSubtotal: $33,500\nTax (8%): $2,680\nTotal Due: $36,180\n\nPayment Terms: Net 30\nDue Date: 2025-01-14",
    "file_type": "txt"
  }' | jq -r '.id')

# Process with AI pipeline
curl -s -X POST "http://localhost:8000/api/v1/documents/$DOC_ID/process" \
  -H "Authorization: Bearer $TOKEN" | jq
```

**Expected output:**

```json
{
  "document_id": "uuid",
  "workflow_run_id": "uuid",
  "status": "completed",
  "message": "Invoice from Acme Corporation for cloud services totaling $36,180, due January 14, 2025."
}
```

---

## Role-Based Access Control

| Role | Permissions |
|------|------------|
| **Admin** | Full access: manage users, process documents, view all data |
| **Analyst** | Upload, process, and update documents; view dashboard |
| **Viewer** | View own uploaded documents only; read-only dashboard |

---

## Industry Use Cases

### Financial Services
Automate invoice processing, flag anomalies (unusual amounts, new vendors, missing PO numbers), route for appropriate approval levels, and generate processing summaries for audit trails.

### Legal Operations
Classify incoming contracts by type, extract key terms and obligations, flag high-risk clauses for attorney review, and generate clause summaries. The Router Agent decides which contracts need senior partner review vs. paralegal processing.

### Customer Support
Triage incoming tickets by severity, extract product and issue details, generate initial acknowledgments, and route to specialized teams. Critical issues get immediate escalation; routine requests get auto-responses.

### Healthcare Administration
Process patient correspondence, insurance claims, and referral letters. The system extracts relevant medical and administrative data while the Router ensures compliance-sensitive documents get appropriate human oversight.

### Supply Chain
Process purchase orders, shipping documents, and vendor communications. The Extractor pulls line items and quantities; the Router flags discrepancies against expected orders.

---

## What This Project Demonstrates

### For Hiring Managers

**Generative AI competency:**
- Prompt engineering for structured output (JSON schema enforcement)
- Multi-step AI pipelines with context passing between stages
- Confidence scoring and fallback handling when AI output is ambiguous
- Cost-aware design (token tracking per workflow step)

**Agentic AI competency:**
- Autonomous decision-making with the Router Agent
- Conditional logic based on AI-derived context, not hardcoded rules
- Human-in-the-loop design (confidence thresholds trigger manual review)
- Observable agent behavior (every decision is logged with reasoning)

**Full-stack engineering:**
- Async Python backend with type-safe ORM (SQLAlchemy 2.0 mapped columns)
- JWT authentication with role-based access control
- React 19 frontend with server components and client-side state management
- Docker Compose for reproducible deployment
- Comprehensive test suite covering API, auth, and AI agent parsing

### For Technical Reviewers

- **No mocking of AI calls in production code** — the agent framework wraps the real Anthropic API with structured parsing and error handling
- **Database design supports audit trails** — every AI decision is persisted with input/output data
- **The orchestrator pattern is production-ready** — error recovery, step timing, and pipeline state management are built in
- **Frontend demonstrates real data flow** — not a static mockup, but a working application that drives the full pipeline from upload through AI processing to result display

---

## Extending the Project

Possible extensions that would further demonstrate capability:

- **File upload with OCR**: Accept PDF/image uploads, use OCR for text extraction before the AI pipeline
- **WebSocket real-time updates**: Stream pipeline progress to the frontend as each agent completes
- **Batch processing**: Queue multiple documents for parallel AI processing via Redis task queue
- **Custom agent configuration**: Admin UI to adjust agent prompts, confidence thresholds, and routing rules
- **RAG integration**: Connect to a vector database for document similarity search and context-aware processing
- **Multi-model support**: Allow switching between AI providers (Anthropic, OpenAI) per agent for cost optimization

---

## Project Structure

```
docflow-ai/
├── backend/
│   ├── app/
│   │   ├── agents/          # AI agent implementations
│   │   │   ├── base.py      # Abstract base agent with Anthropic client
│   │   │   ├── classifier.py # Document classification
│   │   │   ├── extractor.py  # Structured data extraction
│   │   │   ├── router.py     # Agentic routing decisions
│   │   │   ├── responder.py  # Response generation
│   │   │   └── orchestrator.py # Multi-agent pipeline coordinator
│   │   ├── middleware/
│   │   │   └── auth.py       # JWT auth, password hashing, RBAC
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── routers/          # FastAPI route handlers
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── config.py         # Environment-based configuration
│   │   ├── database.py       # Async database session management
│   │   └── main.py           # Application entry point
│   ├── tests/                # Pytest test suite
│   ├── alembic/              # Database migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js App Router pages
│   │   ├── components/       # Reusable UI components
│   │   ├── lib/              # API client and auth context
│   │   └── types/            # TypeScript type definitions
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## License

MIT License. Built as a portfolio project demonstrating Generative AI and Agentic AI capabilities in a full-stack context.
