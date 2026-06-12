# ProposalFlow AI — Interview Q&A Prep Guide

> Use this document to prepare for technical interviews. Each question is something an interviewer might ask about this project.

---

## 1. Architecture & System Design

### Q: Walk me through the architecture of ProposalFlow AI.
**A:** ProposalFlow AI is a full-stack multi-agent business automation platform. The architecture has 6 layers:

1. **Frontend** — Streamlit dashboard with 7 pages (dashboard, CRM, proposal generator, quotations, emails, knowledge base, chat)
2. **API Gateway** — Nginx reverse proxy routing to FastAPI (port 8000) and Streamlit (port 8501)
3. **Backend** — FastAPI with async SQLAlchemy, 9 routers, 4 service modules, and JWT authentication
4. **Agent Layer** — LangGraph StateGraph with a Supervisor agent that routes to 5 specialized agents
5. **RAG Layer** — FAISS vector store with Google Gemini embeddings for document retrieval
6. **Data Layer** — PostgreSQL 16 for structured data, FAISS index files for vector data

The data flow: User → Streamlit → FastAPI → LangGraph Supervisor → Specialized Agent (with RAG context) → Response → API → UI

### Q: Why did you choose LangGraph over other orchestration frameworks?
**A:** LangGraph provides several advantages for this use case:
- **StateGraph pattern** gives explicit control over agent routing via conditional edges
- **Cyclical workflows** — agents return to the Supervisor for further routing or termination
- **State management** — shared `TypedDict` state flows through all nodes with automatic message append via `add_messages` reducer
- **Async support** — native `ainvoke()` for non-blocking execution in FastAPI
- I chose the manual StateGraph over `langgraph-supervisor` library to maintain full control over routing logic and demonstrate deeper understanding of the framework.

### Q: How does the Supervisor agent decide which agent to call?
**A:** The Supervisor agent receives the full conversation history plus a system prompt listing all available agents. It calls Gemini 2.0 Flash and returns a structured JSON response: `{"next_agent": "proposal_generator", "reason": "User wants to create a proposal"}`. The `route_agent()` function validates this against a set of known agents and routes accordingly. Invalid targets default to `FINISH`. The routing uses LangGraph's `add_conditional_edges` for clean separation.

---

## 2. RAG Pipeline

### Q: Explain your RAG implementation.
**A:** The RAG pipeline has 5 stages:

1. **Document Loading** (`DocumentLoaderFactory`) — Supports PDF (pypdf), DOCX (python-docx), and TXT. Auto-detects format by extension.
2. **Chunking** (`RecursiveCharacterTextSplitter`) — 800-token chunks with 150-token overlap using hierarchical separators (`\n\n`, `\n`, `. `, ` `, ``).
3. **Embedding** — `GoogleGenerativeAIEmbeddings(model="models/embedding-001")` with singleton pattern via `@lru_cache`.
4. **Vector Store** — Thread-safe `FAISSManager` with `RLock` for concurrent access. Supports create, add, save, load, delete, search, and `get_retriever()`.
5. **Retrieval** — `retrieve_context(query, k=5)` returns formatted context with numbered sources and metadata.

### Q: Why FAISS instead of ChromaDB or Pinecone?
**A:** FAISS was chosen for three reasons:
- **Lightweight** — no separate server, runs in-process
- **Speed** — optimized for similarity search (Meta's research library)
- **Simplicity** — serializable to disk, perfect for single-instance deployment
For production scale, I'd migrate to Pinecone or Weaviate for multi-node distribution.

### Q: How do you handle the cold-start problem (no documents uploaded yet)?
**A:** The `FAISSManager._ensure_store()` transparently loads the index from disk if it exists. If no index exists, the retriever catches the exception and returns empty context. Agents have fallback prompts that work without RAG context.

---

## 3. Multi-Agent System

### Q: How many agents do you have, and what does each one do?
**A:** 6 agents total:
| Agent | Role | Key Output |
|-------|------|-----------|
| **Supervisor** | Routes requests, analyzes intent | `next_agent` routing decision |
| **Client Analysis** | Extracts requirements from documents | Scope, deliverables, timeline, budget |
| **Proposal Generator** | Creates professional proposals | Markdown proposal with sections |
| **Pricing** | Calculates costs | Line-item quotation with rates/multipliers |
| **Email** | Drafts client emails | Subject + body for 4 email types |
| **CRM** | Manages client data | Structured JSON instructions |

### Q: What happens if an agent fails?
**A:** Every agent node wraps the LLM call in `try/except`. On failure:
1. An error `AIMessage` is appended to the conversation
2. `next_agent` is set to `FINISH` to prevent infinite loops
3. The error is logged with full traceback
4. The API layer returns a proper HTTP 500 with the error detail

### Q: How do you prevent infinite loops in the agent graph?
**A:** Three safeguards:
1. The Supervisor validates `next_agent` against a whitelist (`VALID_AGENTS`); unknown values default to `FINISH`
2. The `route_agent()` function in `graph.py` also validates against the same set
3. LangGraph has built-in recursion limits (default 25 steps)

---

## 4. Backend & Database

### Q: Why async SQLAlchemy instead of sync?
**A:** FastAPI is an async framework. Using sync database calls would block the event loop and negate FastAPI's concurrency benefits. With `asyncpg` and `AsyncSession`, database queries execute non-blocking, allowing the server to handle many concurrent requests efficiently.

### Q: Explain your database schema.
**A:** 7 tables with clear relationships:
- **Users** → Auth (email, hashed_password, role)
- **Clients** → CRM (name, company, status lifecycle)
- **Projects** → Client child (1:N), tracks scope/budget/timeline
- **Proposals** → Project child (1:N), versioned with status workflow
- **FollowUps** → Client/Project child, date-based scheduling
- **Documents** → Knowledge base files, tracks chunk_count
- **ChatHistory** → Session-based message storage, includes agent_name

Key design decisions:
- `CASCADE` delete on Client→Projects→Proposals
- `SET NULL` on FollowUp→Project (keep follow-up if project deleted)
- Version tracking on Proposals (incrementing per project)

### Q: How did you handle database migrations?
**A:** Alembic with async engine support. The `alembic/env.py` uses `create_async_engine` with `asyncio.run()`. All models are imported so autogenerate can detect schema changes. The Docker CMD runs `alembic upgrade head` before starting uvicorn.

---

## 5. Authentication

### Q: Describe your JWT implementation.
**A:** Three components:
1. **`jwt_handler.py`** — bcrypt password hashing via `passlib`, JWT creation/verification via `python-jose`
2. **`dependencies.py`** — FastAPI dependencies: `get_current_user` (extracts user from Bearer token), `require_admin` (role guard)
3. **`auth.py` router** — `/register`, `/login`, `/me` endpoints

Token flow: User registers → logs in → receives JWT with `sub=email, role=user` → includes token in `Authorization: Bearer` header → dependency extracts and validates.

---

## 6. Docker & Deployment

### Q: Explain your Docker Compose setup.
**A:** 5 services:
1. **db** — PostgreSQL 16 Alpine with healthcheck (`pg_isready`)
2. **backend** — FastAPI built from Dockerfile, `depends_on: db` with `service_healthy` condition
3. **frontend** — Streamlit with separate Dockerfile, connects to backend via Docker network
4. **nginx** — Reverse proxy routing `/` → Streamlit, `/api` → FastAPI, WebSocket support
5. **pgadmin** — Database admin UI (dev only)

Key decisions: named volumes for persistence, `app-network` bridge for inter-service communication, healthcheck ensures migrations don't run before DB is ready.

---

## 7. Testing

### Q: What's your testing strategy?
**A:** Three test suites:
1. **Router tests** — End-to-end API tests using `httpx.AsyncClient` with ASGI transport. Tests CRUD operations, validation, auth flows.
2. **Agent tests** — Unit tests for state structure, graph compilation, routing logic, and supervisor JSON parsing.
3. **RAG tests** — Tests for document loading, chunking (size, metadata preservation), and graceful empty-store retrieval.

Test infrastructure: SQLite async for test DB, `conftest.py` with fixtures for session and client, dependency override pattern for database injection.

---

## 8. Resume Talking Points

> "I built a production-ready multi-agent AI system using LangGraph with 6 specialized agents orchestrated through a Supervisor pattern, achieving automated end-to-end business workflow management."

> "I implemented a RAG pipeline integrating FAISS vector search with Google Gemini embeddings, supporting multi-format document ingestion and enabling context-aware AI generation."

> "The full-stack platform includes an async FastAPI backend with 22 REST endpoints, 7 PostgreSQL tables with async ORM, JWT authentication, and Docker Compose deployment with Nginx reverse proxy."

---

## 9. Technical Depth Questions

### Q: How would you scale this to handle 1000 concurrent users?
**A:** 
- Replace FAISS with Pinecone/Weaviate (distributed vector store)
- Add Redis for caching and rate limiting
- Use Kubernetes for container orchestration
- Implement connection pooling (asyncpg pool already in place)
- Add a job queue (Celery/Redis) for long-running agent tasks
- Cache compiled LangGraph workflows

### Q: What are the limitations of this approach?
**A:**
- FAISS is single-instance (not distributed)
- No streaming responses (agents complete fully before returning)
- Supervisor makes single-hop routing decisions (could add multi-step planning)
- No agent memory across sessions (each request is stateless except for chat history)
