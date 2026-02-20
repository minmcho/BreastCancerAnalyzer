# BioMed Product Manager — AI-Powered Healthcare & Biomedical Product Management Platform

A full-stack, agentic product management platform purpose-built for healthcare and biomedical product development. Powered by Claude AI (claude-opus-4-6) with adaptive thinking for intelligent regulatory, clinical, market, and risk analysis.

---

## Overview

Managing healthcare and biomedical products through their lifecycle — from early-stage research to regulatory approval and commercialization — is uniquely complex. This platform combines structured product lifecycle management with four specialized AI agents that provide expert guidance at every stage.

### Key Capabilities

| Feature | Description |
|---------|-------------|
| **Product Lifecycle Tracking** | Manage products across 6 stages: Research → Preclinical → Clinical Trial → Regulatory Review → Approved → Market |
| **Regulatory Compliance Agent** | FDA (510k, PMA, De Novo), CE Mark, EMA pathway analysis with ISO standards |
| **Clinical Analysis Agent** | Trial design, patient population sizing, safety & efficacy endpoint planning |
| **Market Research Agent** | TAM/SAM/SOM analysis, competitor landscape, pricing strategy, market access |
| **Risk Assessment Agent** | Multi-dimensional risk scoring (technical, regulatory, market, clinical) with mitigation plans |
| **Analytics Dashboard** | Portfolio overview, pipeline visualization, risk matrix, budget tracking |
| **Workflow Management** | Kanban-style task tracking per product with team assignments |
| **Document Repository** | Centralized regulatory, clinical, and market documents |
| **Mobile-Responsive PWA** | Works on desktop, tablet, and mobile as a Progressive Web App |

---

## Architecture

```
BreastCancerAnalyzer/
├── backend/                    # Python FastAPI + SQLAlchemy
│   ├── main.py                 # App entry point, CORS, router registration
│   ├── database.py             # SQLAlchemy SQLite setup
│   ├── requirements.txt
│   ├── models/                 # Database models + Pydantic schemas
│   │   ├── product.py          # Product model (6 stages, 6 categories)
│   │   ├── workflow.py         # Workflow model (Kanban stages)
│   │   ├── agent_conversation.py # AI conversation history
│   │   └── document.py         # Document management
│   ├── routers/                # FastAPI route handlers
│   │   ├── products.py         # CRUD + stats
│   │   ├── agents.py           # Streaming SSE AI endpoints
│   │   ├── workflows.py        # Workflow CRUD
│   │   ├── documents.py        # Document CRUD
│   │   └── analytics.py        # Portfolio analytics
│   └── agents/                 # Claude AI agent implementations
│       ├── base_agent.py       # Streaming agentic loop with tool use
│       ├── regulatory_agent.py # FDA/EMA/CE regulatory expert
│       ├── clinical_agent.py   # Clinical trials & evidence expert
│       ├── market_agent.py     # Market research & strategy expert
│       └── risk_agent.py       # Risk assessment & mitigation expert
│
└── frontend/                   # React 18 + Vite + TailwindCSS
    ├── src/
    │   ├── App.jsx             # Router with all routes
    │   ├── services/api.js     # API client with SSE streaming
    │   ├── components/
    │   │   ├── Layout.jsx      # Sidebar + header shell
    │   │   ├── AgentChatWindow.jsx  # Real-time streaming chat
    │   │   ├── ProductCard.jsx
    │   │   ├── ProductForm.jsx
    │   │   └── WorkflowCard.jsx
    │   └── pages/
    │       ├── Dashboard.jsx   # Portfolio overview + charts
    │       ├── Products.jsx    # Product catalog with filters
    │       ├── ProductDetail.jsx # Tabs: overview, workflows, AI analysis
    │       ├── Agents.jsx      # Agent hub
    │       ├── AgentDetail.jsx # Full agent chat interface
    │       ├── Analytics.jsx   # Charts & pipeline view
    │       ├── Workflows.jsx   # Kanban board
    │       └── Documents.jsx   # Document repository
    └── public/manifest.json   # PWA manifest
```

---

## AI Agents

All agents use **Claude claude-opus-4-6** with **adaptive thinking** (`thinking: {type: "adaptive"}`) and stream responses in real time via Server-Sent Events (SSE).

Each agent follows a **manual agentic loop** — Claude decides which tools to call, the backend executes them and returns results, and Claude continues reasoning until it produces a final answer.

### Regulatory Compliance Agent
- **Expertise**: FDA 510(k), PMA, De Novo, CE Mark Class I/II/III, EMA MAA, ISO 13485/14971
- **Tools**: `check_fda_requirements`, `check_ce_marking_requirements`, `assess_regulatory_timeline`, `check_iso_standards`, `generate_regulatory_strategy`

### Clinical Analysis Agent
- **Expertise**: Phase I-III trial design, patient population sizing, safety/efficacy endpoints, GCP compliance
- **Tools**: `analyze_clinical_endpoints`, `assess_patient_population`, `check_safety_requirements`, `evaluate_evidence_requirements`, `recommend_trial_design`

### Market Research Agent
- **Expertise**: Healthcare market sizing, competitive intelligence, reimbursement strategy, pricing
- **Tools**: `analyze_market_size`, `identify_competitors`, `assess_market_access`, `estimate_pricing_strategy`, `calculate_tam_sam_som`

### Risk Assessment Agent
- **Expertise**: Technical, regulatory, market, and clinical risk scoring (FMEA, ISO 14971)
- **Tools**: `assess_technical_risk`, `assess_regulatory_risk`, `assess_market_risk`, `assess_clinical_risk`, `generate_risk_mitigation_plan`

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- An Anthropic API key

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env

uvicorn main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

### Environment Variables

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key (required for AI agents) |
| `SECRET_KEY` | JWT secret key |
| `DATABASE_URL` | SQLAlchemy database URL (default: SQLite) |

---

## Product Lifecycle Stages

Research → Preclinical → Clinical Trial → Regulatory Review → Approved → Market

## Product Categories

Medical Device | Pharmaceutical | Diagnostic | Digital Health | Biomarker | Therapeutic

---

## API Reference

Base URL: `http://localhost:8000/api`

### Products
- `GET /products` — List all (filterable by category, stage, risk_level)
- `POST /products` — Create
- `GET /products/{id}` — Details
- `PUT /products/{id}` — Update
- `DELETE /products/{id}` — Delete
- `GET /products/stats/summary` — Portfolio statistics

### AI Agents (Streaming SSE)
- `POST /agents/regulatory/analyze`
- `POST /agents/clinical/analyze`
- `POST /agents/market/analyze`
- `POST /agents/risk/analyze`

**Request**: `{"query": "...", "context": {}, "product_id": null}`
**Response**: SSE stream with `{"type": "text"|"tool_use"|"done", ...}`

### Analytics
- `GET /analytics/overview` — Portfolio KPIs
- `GET /analytics/pipeline` — Stage breakdown
- `GET /analytics/risk-matrix` — Risk matrix

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| AI Engine | Claude claude-opus-4-6 — Adaptive Thinking + Tool Use |
| Backend | Python 3.11, FastAPI, SQLAlchemy |
| Database | SQLite (dev) / PostgreSQL-compatible |
| Frontend | React 18, Vite, React Router 6 |
| Styling | TailwindCSS |
| Charts | Recharts |
| Mobile | Progressive Web App (PWA) |