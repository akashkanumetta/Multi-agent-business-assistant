<div align="center">

# 🚀 ProposalFlow AI

### Multi-Agent Business Assistant

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.2+-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![Gemini](https://img.shields.io/badge/Gemini_2.0_Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.39+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)

**An AI-powered web application that automates business workflows — proposal generation, quotation creation, client requirement analysis, email drafting, and CRM management — using multiple AI agents orchestrated via LangGraph.**

[Features](#-features) • [Architecture](#-architecture) • [Quick Start](#-quick-start) • [API Docs](#-api-documentation) • [Tech Stack](#-tech-stack)

</div>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎯 **Multi-Agent Orchestration** | 6 specialized AI agents coordinated by a Supervisor agent via LangGraph StateGraph |
| 📄 **Proposal Generation** | Professional project proposals with customizable templates (Software Dev, AI/ML, Web Apps, Consulting) |
| 💰 **Quotation Engine** | Automated cost estimation with role-based rates, complexity multipliers, and line-item breakdowns |
| 📧 **Email Drafting** | Context-aware email generation for outreach, follow-ups, proposal delivery, and thank-you notes |
| 🔍 **RAG Knowledge Base** | Upload PDF/DOCX/TXT documents, auto-chunk, embed with Gemini, and retrieve via FAISS vector search |
| 📊 **CRM Management** | Client lifecycle tracking (lead → active → closed), project management, and follow-up scheduling |
| 💬 **Chat Assistant** | Interactive multi-turn chat with agent routing visualization |
| 📈 **Analytics Dashboard** | Real-time metrics: pipeline funnel, client distribution, proposal acceptance rates |
| 🔐 **JWT Authentication** | Role-based access control (user/admin roles) |
| 🐳 **Docker Deployment** | Single-command deployment with Docker Compose (PostgreSQL, FastAPI, Streamlit, Nginx) |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    🌐 Nginx Reverse Proxy                       │
│                    (Port 80 → Routes traffic)                   │
├──────────────────────────┬──────────────────────────────────────┤
│                          │                                      │
│  ┌────────────────────┐  │  ┌────────────────────────────────┐  │
│  │  Streamlit Frontend │  │  │     FastAPI Backend            │  │
│  │  (Port 8501)        │  │  │     (Port 8000)                │  │
│  │                     │  │  │                                │  │
│  │  📊 Dashboard       │──┼──│  /api/v1/clients               │  │
│  │  👥 Clients         │  │  │  /api/v1/projects              │  │
│  │  📝 Proposals       │  │  │  /api/v1/proposals/generate    │  │
│  │  💰 Quotations      │  │  │  /api/v1/quotations/generate   │  │
│  │  📧 Emails          │  │  │  /api/v1/emails/generate       │  │
│  │  📚 Knowledge Base  │  │  │  /api/v1/documents/upload      │  │
│  │  💬 Chat            │  │  │  /api/v1/chat                  │  │
│  └────────────────────┘  │  └───────────┬────────────────────┘  │
│                          │              │                       │
│                          │  ┌───────────▼────────────────────┐  │
│                          │  │  🤖 LangGraph Agent System     │  │
│                          │  │                                │  │
│                          │  │  ┌─────────────────────────┐   │  │
│                          │  │  │   🎯 Supervisor Agent    │   │  │
│                          │  │  │   (Routes to specialists)│   │  │
│                          │  │  └────────┬────────────────┘   │  │
│                          │  │           │                     │  │
│                          │  │  ┌────────▼────────────────┐   │  │
│                          │  │  │ 🔍 Client Analysis      │   │  │
│                          │  │  │ 📝 Proposal Generator   │   │  │
│                          │  │  │ 💰 Pricing Engine       │   │  │
│                          │  │  │ 📧 Email Drafter        │   │  │
│                          │  │  │ 📊 CRM Manager          │   │  │
│                          │  │  └────────┬────────────────┘   │  │
│                          │  └───────────┼────────────────────┘  │
│                          │              │                       │
│  ┌───────────────────────┼──────────────┼────────────────────┐  │
│  │                       │              │                    │  │
│  │  📄 FAISS Vector Store│  🗄️ PostgreSQL Database           │  │
│  │  (RAG Knowledge Base) │  (Clients, Projects, Proposals)   │  │
│  └───────────────────────┴──────────────┴────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **User Query** → Streamlit UI sends HTTP request to FastAPI
2. **FastAPI** → Validates request, routes to appropriate service
3. **Service Layer** → Invokes LangGraph workflow with Supervisor Agent
4. **Supervisor Agent** → Analyzes intent, routes to specialized agent(s)
5. **Specialized Agent** → Retrieves context from FAISS (RAG), queries PostgreSQL, calls Gemini API
6. **Response** → Agent returns structured output → FastAPI formats → Streamlit displays

---

## 🚀 Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & Docker Compose
- [Google Gemini API Key](https://makersuite.google.com/app/apikey)

### 1. Clone & Configure

```bash
git clone https://github.com/yourusername/proposalflow-ai.git
cd proposalflow-ai

# Set up environment variables
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### 2. Launch with Docker

```bash
docker-compose up --build
```

### 3. Access the Application

| Service | URL |
|---------|-----|
| 🌐 **Main App** (via Nginx) | http://localhost |
| 📊 **Streamlit Dashboard** | http://localhost:8501 |
| ⚡ **FastAPI Backend** | http://localhost:8000 |
| 📖 **API Documentation** | http://localhost:8000/docs |
| 🗄️ **pgAdmin** | http://localhost:5050 |

---

## 📖 API Documentation

FastAPI auto-generates interactive API docs at `/docs` (Swagger UI) and `/redoc`.

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/proposals/generate` | Generate AI proposal |
| `POST` | `/api/v1/quotations/generate` | Generate AI quotation |
| `POST` | `/api/v1/emails/generate` | Generate email draft |
| `POST` | `/api/v1/documents/upload` | Upload to knowledge base |
| `POST` | `/api/v1/chat/` | Chat with AI assistant |
| `GET`  | `/api/v1/clients/` | List clients |
| `GET`  | `/api/v1/projects/` | List projects |
| `GET`  | `/api/v1/analytics/overview` | Dashboard metrics |

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Streamlit | Interactive dashboard with 7 pages |
| **Backend** | FastAPI | Async REST API with auto-docs |
| **AI Agents** | LangGraph + Gemini 2.0 Flash | Multi-agent orchestration |
| **RAG** | FAISS + Gemini Embeddings | Document retrieval |
| **Database** | PostgreSQL 16 | Persistent storage |
| **ORM** | SQLAlchemy 2.0 (async) | Database operations |
| **Migrations** | Alembic | Schema versioning |
| **Auth** | JWT (python-jose) | Role-based access |
| **Proxy** | Nginx | Reverse proxy & routing |
| **Deployment** | Docker Compose | Container orchestration |

---

## 📁 Project Structure

```
proposalflow-ai/
├── app/                    # FastAPI Backend
│   ├── main.py             # App entry point
│   ├── config.py           # Settings (pydantic-settings)
│   ├── database.py         # Async SQLAlchemy engine
│   ├── models/             # ORM models (7 tables)
│   ├── schemas/            # Pydantic request/response schemas
│   ├── routers/            # API route handlers (8 routers)
│   └── services/           # Business logic layer
├── agents/                 # LangGraph Multi-Agent System
│   ├── graph.py            # StateGraph workflow definition
│   ├── supervisor.py       # Supervisor routing agent
│   ├── client_analysis.py  # Client analysis agent
│   ├── proposal_generator.py
│   ├── pricing.py          # Pricing/quotation agent
│   ├── email_agent.py      # Email drafting agent
│   ├── crm_agent.py        # CRM management agent
│   ├── state.py            # Shared agent state
│   ├── prompts/            # System prompts for each agent
│   └── tools/              # Agent tool functions
├── rag/                    # RAG Pipeline
│   ├── loader.py           # PDF/DOCX/TXT loaders
│   ├── chunker.py          # Text splitting (800/150)
│   ├── embeddings.py       # Gemini embeddings
│   ├── vector_store.py     # FAISS index management
│   └── retriever.py        # Context retrieval
├── frontend/               # Streamlit Frontend
│   ├── app.py              # Main dashboard
│   ├── api_client.py       # HTTP client for FastAPI
│   └── pages/              # 7 Streamlit pages
├── templates/              # Proposal/quotation/email templates
├── alembic/                # Database migrations
├── docker-compose.yml      # Multi-service orchestration
├── Dockerfile              # Backend container
├── nginx/nginx.conf        # Reverse proxy config
└── requirements.txt        # Python dependencies
```

---

## 🧪 Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/ -v --asyncio-mode=auto

# Run specific test suite
pytest tests/test_agents/ -v
pytest tests/test_rag/ -v
pytest tests/test_routers/ -v
```

---

## 📝 Resume Bullet Points

> - **Designed and implemented a multi-agent AI system** using LangGraph StateGraph with 6 specialized agents (Supervisor, Client Analysis, Proposal Generator, Pricing, Email, CRM) orchestrated through conditional routing, achieving automated end-to-end business workflow management
> - **Built a production-ready RAG pipeline** integrating FAISS vector search with Google Gemini embeddings, supporting PDF/DOCX/TXT document ingestion with configurable chunking (800-token, 150-overlap), enabling context-aware proposal and quotation generation
> - **Developed a full-stack business automation platform** with FastAPI async backend (8 REST API endpoints), PostgreSQL database (7 tables with async ORM), Streamlit dashboard (7 pages), JWT authentication, and Docker Compose deployment — reducing proposal creation time from hours to minutes

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ using LangGraph, Google Gemini, and FastAPI**

</div>
