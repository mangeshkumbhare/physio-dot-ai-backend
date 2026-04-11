# PhysioDotAI — Workspace Instructions

## Architecture

LangGraph RAG pipeline for clinical physiotherapy Q&A. **5-node pipeline** (post-refactor — README mentions 9 nodes but current code uses 5):

```
safety_node → retrieval_node → reranking_node → reasoning_node → citation_node
```

- Backend: FastAPI (`app/`) + LangGraph agent (`app/agents/`)
- Vector store: FAISS + BM25 hybrid search, index lives in `data/faiss_index/`
- Embeddings + chat: Azure OpenAI only (no OpenAI direct)
- Frontend: React + Vite + Tailwind (`ai_tool_frontend/`)
- Config: Pydantic BaseSettings loaded from `.env` (`config/settings.py`)

See [README.md](../README.md) for full architecture diagram and PDF chunk schema.

## Build & Test

```bash
# Backend
pip install -r requirements.txt
uvicorn app.main:app --reload          # http://localhost:8000 | docs at /docs

# Frontend
cd ai_tool_frontend
npm install
npm run dev                            # http://localhost:5173

# Ingest PDFs (drop files in data/raw_pdfs/ first)
python scripts/ingest_pdfs.py          # smart sync (skip already-indexed)
python scripts/ingest_pdfs.py --rebuild  # full rebuild
python scripts/ingest_pdfs.py --status   # show index state

# Evaluation (requires populated FAISS index)
python evaluation/physio_test_cases.py

# Interactive CLI
python scripts/cli.py
python scripts/cli.py --query "What is the Lachman test?"
```

## Environment Variables

Copy `.env.example` → `.env`. Required vars (server will not start without them):

| Variable | Example |
|---|---|
| `AZURE_OPENAI_ENDPOINT` | `https://YOUR_RESOURCE.openai.azure.com/` |
| `AZURE_OPENAI_API_KEY` | `your-key` |
| `AZURE_OPENAI_API_VERSION` | `2024-08-01-preview` |
| `AZURE_OPENAI_CHAT_DEPLOYMENT` | `gpt-4o` |
| `AZURE_OPENAI_EMBEDDING_DEPLOYMENT` | `text-embedding-3-large` |

Optional: `RERANKER_MODEL` (default `BAAI/bge-reranker-large`, ~1.3 GB download on first use — use `bge-reranker-base` for lighter hardware), `RETRIEVAL_TOP_K` (20), `RERANK_TOP_K` (5), `CORS_ORIGINS` (*).

## Conventions

### Agent Nodes

All nodes share the same signature — take state, return updated state:

```python
def my_node(state: PhysioAgentState) -> PhysioAgentState:
    value = state.get("some_key")
    # ... process ...
    return {**state, "output_key": result}
```

New nodes must be added to `app/agents/physio_agent.py` (StateGraph wiring).

### PhysioAgentState Keys

`query`, `is_safe`, `safety_message`, `retrieved_chunks`, `reranked_chunks`, `answer`, `citations`, `evidence`, `confidence_score`, `follow_up_questions`, `error`

### API

- `POST /api/v1/query` — `{"question": str}` (5–2000 chars) → `PhysioResponse`
- `GET /api/v1/knowledge-base` — returns indexed document list
- `GET /health` — `{"status": "ok"}`
- Request/response models: `app/models/request.py`, `app/models/response.py`

### Frontend API Client

All backend calls go through `ai_tool_frontend/src/api/client.js` (`submitQuery`, `fetchKnowledgeBase`). Vite proxies `/api/v1` to the FastAPI backend.

## Pitfalls

- **FAISS index must be populated** before running the server or evaluation. If `data/faiss_index/` is empty, run `python scripts/ingest_pdfs.py` with PDFs in `data/raw_pdfs/`.
- **`.env` is required** — there is no fallback for Azure credentials. Missing vars raise a Pydantic validation error at startup.
- **`torch` / `sentence-transformers`** download ~1.3 GB on first use for the BGE reranker. Set `RERANKER_MODEL=BAAI/bge-reranker-base` for lighter installs.
- **README describes 9 nodes** (including `query_analysis`, `dual_explanation`, `image_suggestion`) but the live agent in `app/agents/physio_agent.py` currently uses 5. Stale node files may still exist under `app/agents/nodes/` — check `physio_agent.py` for the authoritative pipeline.
- **`Physio_dot_AI_App/`** is a separate Vercel-deployed frontend. Don't confuse it with the primary `ai_tool_frontend/`.
- The `reasoning_node` LLM call uses `temperature=0.1` — keep deterministic for clinical accuracy.
- Dr. Sharvari Kumbhare's sources receive a `±2.0` priority boost in `reranking_node`. This is intentional — do not remove it.
