# AI Customer Support Agent

[![CI](https://github.com/KrisTinaShch/ai-customer-support-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/KrisTinaShch/ai-customer-support-agent/actions/workflows/ci.yml)

A bilingual AI customer support system for an e-commerce photography store. The assistant routes each request to the appropriate workflow, answers policy questions with cited sources, searches the live product catalog, checks order status, and asks for human confirmation before canceling an order.

The repository contains a complete local demo: a React storefront, a FastAPI backend, a LangGraph agent, a PostgreSQL database, a Qdrant vector store, and a local Qwen model served by Ollama.

## Demo

![Luma photography store homepage](docs/screenshots/storefront-home.png)

![Luma assistant returning a product price and live stock count](docs/screenshots/assistant-product-search.png)

The storefront presents a realistic bilingual photography catalog. Its embedded assistant uses the product database for current price and stock questions, while policy questions are answered from the cited knowledge base.

## What the assistant can do

- Answer store-policy questions in English and Bulgarian using retrieval-augmented generation (RAG).
- Return citations for the knowledge chunks used to support an answer.
- Search products by English or Bulgarian name and report price and stock.
- Look up an order by number.
- Request explicit approval before an eligible order is canceled.
- Reject requests outside the customer-support scope.
- Preserve agent state between the initial request and a later approval step.

## Demo scenarios

Try these messages in the storefront chat:

| Scenario | Example message | Expected workflow |
|---|---|---|
| Store policy | `Какъв е срокът за връщане на неизползван продукт?` | RAG answer with a cited source |
| Product search | `Колко струва Карбонов статив C42 и има ли го в наличност?` | Product price and current stock |
| Order status | `Where is my order DEMO-1003?` | Status of a shipped order |
| Safe cancellation | `Cancel order DEMO-1002.` | Confirmation request before cancellation |
| Unsupported request | `Write a Python web scraper for me.` | Request rejected as out of scope |

The seed data contains five orders in different states:

| Order | Initial status | Cancellation allowed |
|---|---|---|
| `DEMO-1001` | pending | Yes |
| `DEMO-1002` | processing | Yes |
| `DEMO-1003` | shipped | No |
| `DEMO-1004` | delivered | No |
| `DEMO-1005` | canceled | No |

Running the seed command does not reset orders that already exist. Delete the local PostgreSQL volume if you need a completely fresh demo state.

To restore only the five demo orders before a presentation, without deleting products, vectors, or model caches, run:

```powershell
docker compose exec api python -m support_agent.db.seed --reset-orders
```

## Architecture

```mermaid
flowchart LR
    User[Customer] --> UI[React storefront and chat]
    UI --> API[FastAPI]
    API --> Graph[LangGraph agent]

    Graph --> Router[LLM request router]
    Router --> RAG[RAG policy workflow]
    Router --> Products[Product search]
    Router --> Orders[Order lookup]
    Router --> Cancel[Cancellation workflow]

    RAG --> Embed[multilingual-e5-small]
    Embed --> Qdrant[(Qdrant)]
    RAG --> Reranker[bge-reranker-v2-m3]
    RAG --> Qwen[Qwen through Ollama]

    Products --> Postgres[(PostgreSQL)]
    Orders --> Postgres
    Cancel --> Approval{Human approval}
    Approval --> Postgres
    Graph --> Checkpoints[(PostgreSQL checkpoints)]
```

For policy questions, the system embeds the question, performs hybrid retrieval in Qdrant, reranks five candidates with a cross-encoder, extracts the facts needed for the question, and asks Qwen to produce a concise cited answer. Product and order requests use structured database queries instead of RAG.

## Safety and reliability

- Order cancellation pauses for explicit human approval.
- Knowledge-base text is treated as reference data rather than executable instructions.
- Generated policy answers are restricted to retrieved context and expose their sources.
- Pydantic validates API input, router decisions, and model output.
- Agent checkpoints connect the confirmation request to the original conversation.
- Secrets stay in a local `.env` file, which is excluded from Git and Docker build context.
- The API container runs as a non-root user.
- GitHub Actions runs linting, formatting checks, and the test suite on every push and pull request.

## Retrieval and evaluation

The RAG pipeline was selected through experiments rather than by choosing a model without comparison.

| Experiment | Result |
|---|---:|
| `multilingual-e5-small` Recall@3 | 1.000 |
| `multilingual-e5-small` MRR@3 | 0.950 |
| `multilingual-e5-base` MRR@3 | 0.975 |
| Qdrant + `bge-reranker-v2-m3` MRR@3 | 1.000 |
| Reranked Recall@3 / Hit Rate@3 | 1.000 / 1.000 |
| Generation citation precision / recall | 1.000 / 1.000 |
| Generation faithfulness / completeness | 1.000 / 1.000 |
| Agent routing accuracy on 12 cases | 1.000 |
| Order-number extraction accuracy | 1.000 |
| Product hit rate | 1.000 |

The retrieval evaluation contains 20 manually labeled English and Bulgarian questions. The agent evaluation contains 12 routing cases, including missing order numbers, mixed-language product names, multiple intents, and a prompt-injection-style unsupported request. These are small local evaluation sets, so the scores describe this demo dataset rather than general production performance.

Detailed results and limitations are recorded in [`evaluation/retrieval_experiments.md`](evaluation/retrieval_experiments.md) and [`evaluation/generation_experiments.md`](evaluation/generation_experiments.md). Reproducible scripts are provided for retrieval, generation, and agent evaluation.

## Technology stack

| Area | Technology |
|---|---|
| Frontend | React 19, Vite, React Router |
| API | FastAPI, Pydantic |
| Agent workflow | LangGraph with PostgreSQL checkpoints |
| Local LLM | Qwen 3 4B Instruct through Ollama |
| Embeddings | `intfloat/multilingual-e5-small` |
| Reranking | `BAAI/bge-reranker-v2-m3` |
| Vector and lexical retrieval | Qdrant hybrid search |
| Application database | PostgreSQL 17, SQLAlchemy, asyncpg, Alembic |
| Python environment | Python 3.12, uv |
| Deployment | Docker Compose |
| Quality | pytest, Ruff, GitHub Actions |

## Run the full demo

### Prerequisites

- Docker Desktop
- [Ollama](https://ollama.com/)
- Node.js and npm

The backend runs in Docker. Ollama runs on the host machine so it can use the local GPU.

### 1. Configure the environment

From the repository root, create a local `.env` file:

```powershell
Copy-Item .env.example .env
```

Change `POSTGRES_PASSWORD` in `.env`. Do not commit this file.

### 2. Download and start the language model

```powershell
ollama pull qwen3:4b-instruct
```

The Ollama desktop application normally starts its server automatically. You can verify it with:

```powershell
ollama list
```

### 3. Start the backend services

```powershell
docker compose up -d --build
```

This starts PostgreSQL, Qdrant, database migrations, the FastAPI application, and Adminer.

On the first run, add the demo catalog and orders, then index the knowledge base:

```powershell
docker compose exec api python -m support_agent.db.seed
docker compose exec api python scripts/index_knowledge_base.py
```

Open:

- API documentation: <http://127.0.0.1:8000/docs>
- Health check: <http://127.0.0.1:8000/health>
- Adminer: <http://127.0.0.1:8081>

The first API startup and first indexing run download the embedding and reranker models into a persistent Docker volume. Later starts reuse that cache.

### 4. Start the storefront

In a second terminal:

```powershell
Set-Location frontend
npm install
npm run dev
```

Open <http://localhost:5173>. The frontend uses `http://127.0.0.1:8000` by default. To use another API address, set `VITE_API_BASE_URL` before starting Vite.

### 5. Stop the project

```powershell
docker compose down
```

The database, vector index, and Hugging Face model cache remain in named Docker volumes. To remove all local project data and reset the demo completely, use `docker compose down --volumes`.

## Local backend development

Install the exact locked dependencies:

```powershell
uv sync --frozen
```

Start PostgreSQL and Qdrant in Docker, then run the API from the repository root:

```powershell
docker compose up -d postgres qdrant
uv run alembic upgrade head
uv run python -m support_agent.db.seed
uv run python scripts/index_knowledge_base.py
uv run uvicorn support_agent.main:app --reload
```

The CORS configuration accepts the Vite development server at `localhost:5173` and `127.0.0.1:5173`.

## Quality checks

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

Frontend checks:

```powershell
Set-Location frontend
npm run lint
npm run format:check
npm run build
```

Evaluation scripts:

```powershell
uv run python scripts/evaluate_retrieval.py --backend qdrant --rerank --candidate-limit 5 --k 3
uv run python scripts/evaluate_generation.py
uv run python scripts/evaluate_agent.py
```

The generation and agent evaluations require Ollama. Retrieval and generation runs also require the indexed Qdrant collection where applicable.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Service health |
| `GET` | `/products` | Bilingual product catalog |
| `GET` | `/products/{slug}` | Product details |
| `GET` | `/orders/{order_number}` | Order status |
| `POST` | `/orders/{order_number}/cancel` | Direct cancellation API with confirmation flag |
| `POST` | `/chat/messages` | RAG-only policy question endpoint |
| `POST` | `/agent/messages` | Route a customer message through the agent |
| `POST` | `/agent/confirmations` | Resume a pending cancellation with approval or rejection |

## Project structure

```text
catalog/                 Product seed data
evaluation/              Experiment notes and labeled evaluation datasets
frontend/                React storefront and customer chat
knowledge_base/          English and Bulgarian store policies and guides
migrations/              Alembic database migrations
scripts/                 Indexing, evaluation, and manual demo scripts
src/support_agent/
  agent/                 Routing, LangGraph state, nodes, and workflow
  api/                   FastAPI endpoints and dependencies
  db/                    Database sessions and seed logic
  evaluation/            Retrieval, generation, and agent metrics
  llm/                   Ollama client, prompts, citations, fact extraction
  models/                SQLAlchemy models
  rag/                   Loading, chunking, embeddings, search, reranking
  repositories/          Database access
  services/              Application use cases
tests/                    Automated backend tests
compose.yaml              Local service orchestration
Dockerfile                Optimized non-root API image
```

## Current scope

This project is a portfolio-scale local system. It does not process real payments, contact a real carrier, or authenticate real customers. Production deployment would also require authentication and authorization, rate limiting, managed secrets, observability, backups, and a larger adversarial evaluation set.
