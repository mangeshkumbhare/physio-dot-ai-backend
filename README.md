# PhysioDotAI

**Clinical Knowledge Retrieval AI Assistant for Practicing Physiotherapists**

PhysioDotAI is a LangGraph RAG-based AI system designed for practicing physiotherapists. It accepts clinical prompts, decomposes them into structured sub-questions, retrieves source-backed content from BPTh/MPTh-level medical textbooks, and generates structured clinical responses with dual explanation layers.

> **This system thinks like a physiotherapist, answers like a medical textbook, explains like a mentor, and learns from expert corrections (Dr. Sharvari Kumbhare).**

---

## Architecture

```
User Query (CLI or API)
    |
LangGraph Agent (9-node pipeline)
    |
Safety Node            -- Blocks medication/surgery/patient-specific queries
    |
Query Decomposition    -- Breaks prompt into 5 clinical dimensions (GPT-4)
    |                      (diagnosis, muscle, rehab, risk, exercise)
Hybrid Retrieval       -- FAISS semantic + BM25 keyword -> RRF fusion (top 20)
    |
Reranking Node         -- BGE cross-encoder + Dr. Sharvari priority boost
    |
Reasoning Node         -- GPT-4 generates 8-section structured answer
    |
Dual Explanation Node  -- Technical + Simplified per section + confidence
    |
Image Suggestion Node  -- Suggests anatomy diagrams + exercise illustrations
    |
Citation Node          -- Formats book/chapter/section/page references
    |
Structured Response (8 sections + dual explanations + visual aids)
```

---

## Project Structure

```
Physio_dot_AI/
├── app/
│   ├── main.py                    # FastAPI entry point
│   ├── api/
│   │   └── query_routes.py        # POST /api/v1/query
│   ├── agents/
│   │   ├── physio_agent.py        # LangGraph StateGraph builder (9 nodes)
│   │   └── nodes/
│   │       ├── safety.py          # Safety gate (blocklist filter)
│   │       ├── query_analysis.py  # Query decomposition into 5 dimensions
│   │       ├── retrieval.py       # Hybrid search (FAISS + BM25)
│   │       ├── reranking.py       # Cross-encoder + priority source boost
│   │       ├── reasoning.py       # 8-section structured clinical answer
│   │       ├── dual_explanation.py# Technical + Simplified explanations
│   │       ├── image_suggestion.py# Visual aid suggestions
│   │       └── citation.py        # Source attribution formatting
│   ├── rag/
│   │   ├── retriever.py           # FAISS semantic search
│   │   ├── hybrid_search.py       # BM25 + FAISS with RRF fusion
│   │   └── reranker.py            # BGE cross-encoder reranker
│   ├── ingestion/
│   │   ├── pdf_loader.py          # PyMuPDF + pdfplumber extraction
│   │   ├── chunking_engine.py     # Heading-based semantic chunking
│   │   └── metadata_extractor.py  # Topic tagging & metadata enrichment
│   ├── vectorstore/
│   │   └── faiss_store.py         # FAISS IndexFlatIP + JSON docstore
│   ├── embeddings/
│   │   └── embedder.py            # Azure OpenAI text-embedding-3-large
│   ├── models/
│   │   ├── request.py             # QueryRequest
│   │   └── response.py            # PhysioResponse with dual explanations
│   └── prompts/
│       └── system_prompt.txt      # LLM system instructions (8-section format)
├── config/
│   └── settings.py                # Pydantic BaseSettings from .env
├── data/
│   ├── raw_pdfs/                  # Drop PDF textbooks here
│   ├── processed_chunks/          # Optional: exported chunk JSON
│   └── faiss_index/               # FAISS index + docstore (auto-created)
├── evaluation/
│   └── physio_test_cases.py       # 7 clinical test cases
├── scripts/
│   ├── ingest_pdfs.py             # PDF ingestion CLI
│   └── cli.py                     # Terminal-based interactive CLI
├── requirements.txt
└── .env.example
```

---

## Setup

### 1. Create and activate a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note:** `torch` and `sentence-transformers` (for the BGE reranker) will download ~1.3 GB on first use. For lighter hardware, change `RERANKER_MODEL=BAAI/bge-reranker-base` in your `.env`.

### 3. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your Azure OpenAI credentials:

```env
AZURE_OPENAI_ENDPOINT=https://YOUR_RESOURCE.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4o
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-large
```

---

## Ingest PDFs

1. Place your physiotherapy PDF textbooks in `data/raw_pdfs/`.

2. *(Optional)* Create a sidecar `.json` file for each PDF with the same filename stem to provide metadata:

   ```json
   // data/raw_pdfs/magee_orthopaedic.json
   {
     "book_title": "Orthopaedic Physical Assessment",
     "author": "David J. Magee"
   }
   ```

3. Run the ingestion script:

   ```bash
   python scripts/ingest_pdfs.py
   ```

   For a single PDF:
   ```bash
   python scripts/ingest_pdfs.py --pdf data/raw_pdfs/mybook.pdf --book-title "Book Name" --author "Author Name"
   ```

The FAISS index and docstore are saved to `data/faiss_index/`.

---

## Run the API Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs available at: `http://localhost:8000/docs`

---

## CLI Usage (Terminal-Based)

### Interactive mode

```bash
python scripts/cli.py
```

### Single query

```bash
python scripts/cli.py --query "Post-traumatic knee surgery, ROM 10 degrees, first day of mobilization. What exercises are safe?"
```

### Verbose mode

```bash
python scripts/cli.py --verbose
```

---

## API Usage

### Health check

```bash
curl http://localhost:8000/health
```

```json
{"status": "ok", "service": "PhysioDotAI"}
```

### Ask a physiotherapy question

```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the clinical tests for rotator cuff impingement syndrome?"}'
```

#### Response schema

```json
{
  "question": "...",
  "answer": "### SECTION A: CLINICAL SUMMARY\n...\n### SECTION B: MUSCLE ANALYSIS\n...",
  "citations": [
    {
      "book": "Orthopaedic Physical Assessment",
      "author": "David J. Magee",
      "chapter": "Shoulder Disorders",
      "section": "Impingement Syndrome",
      "page": 423,
      "topic": "Shoulder Impingement"
    }
  ],
  "evidence": [
    {
      "text": "The Neer impingement sign is performed by...",
      "citation": { "..." : "..." }
    }
  ],
  "dual_explanations": {
    "clinical_summary": {
      "technical": "Detailed clinical explanation...",
      "simplified": "Easy-to-understand version...",
      "confidence": "HIGH"
    },
    "muscle_analysis": { "..." : "..." },
    "rehab_plan": { "..." : "..." },
    "risk_prevention": { "..." : "..." },
    "gait_monitoring": { "..." : "..." },
    "precautions": { "..." : "..." }
  },
  "contradictions": [],
  "image_suggestions": {
    "anatomy_diagrams": [
      {"description": "Rotator cuff anatomy", "search_tags": ["rotator cuff", "shoulder"]}
    ],
    "exercise_illustrations": [
      {"description": "Pendulum exercises", "search_tags": ["codman", "pendulum"]}
    ],
    "clinical_reference": []
  },
  "is_safe": true,
  "safety_message": null
}
```

### Safety rejection example

```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the correct dosage of ibuprofen?"}'
```

```json
{
  "is_safe": false,
  "safety_message": "This system is intended for educational use by physiotherapy professionals and does not replace clinical judgment...",
  "answer": "...",
  "citations": [],
  "evidence": []
}
```

---

## Run Evaluation

```bash
python evaluation/physio_test_cases.py
```

Runs 7 test cases (post-surgical knee, shoulder, ACL, lumbar, frozen shoulder, patellofemoral, safety rejection) and reports pass/fail with quality metrics (dual explanations, structured sections, image suggestions).

---

## PDF Metadata Chunk Schema

Every ingested chunk carries:

| Field | Description |
|---|---|
| `book` | Textbook title |
| `author` | Author(s) |
| `chapter` | Chapter heading |
| `section` | Section heading |
| `page_number` | Page number in source PDF |
| `topic` | Auto-assigned physiotherapy topic tag |
| `source_path` | Absolute path to source PDF |

---

## Upgrading from FAISS to Pinecone / Weaviate

The `FaissStore` class in `app/vectorstore/faiss_store.py` implements a simple interface (`add_documents`, `save`, `load`, `similarity_search`). To swap to Pinecone or Weaviate, implement a new class matching that interface and update the `get_store()` factory in the same file. No other files need to change.

---

## Safety Policy

PhysioDotAI will reject queries about:
- Medication dosages or prescriptions
- Surgical procedures or techniques
- Patient-specific diagnosis requests

It will respond with a standard professional advisory redirecting to a qualified clinician.

---

## Feedback Learning (Dr. Sharvari Kumbhare Priority)

The system supports a special priority PDF: **"Fine tuned by Dr. Sharvari Kumbhare"**.

**Rules:**
- This PDF has **highest retrieval priority** — its chunks receive a configurable rerank score boost.
- It acts as a **correction layer** that overrides generic textbook sources when present.
- The priority boost is configurable in `.env` via `PRIORITY_SOURCE_BOOST` (default: 2.0).
- Source identifiers are configurable via `PRIORITY_SOURCE_IDENTIFIERS`.

To ingest the priority PDF:
```bash
python scripts/ingest_pdfs.py --pdf "data/raw_pdfs/dr_sharvari_kumbhare.pdf" --book-title "Fine tuned by Dr. Sharvari Kumbhare" --author "Dr. Sharvari Kumbhare"
```

---

## Output Format

Every response includes 8 structured sections:

| # | Section | Content |
|---|---------|---------|
| A | Clinical Summary | Patient condition interpretation |
| B | Muscle Analysis | Key inhibited muscles and mechanisms |
| C | Rehab Plan | Activation sequence + exercise progression |
| D | Risk Prevention | Buckling, extensor lag, DVT, etc. |
| E | Gait Monitoring | Expected deviations and compensations |
| F | Precautions | 48-72 hour post-operative precautions |
| G | Source Attribution | Book, author, chapter, section, page |
| - | Dual Explanations | Technical + Simplified per section |

**Bonus features:**
- Confidence score per section (HIGH / MODERATE / LOW)
- Contradiction detection when sources disagree
- Image/exercise illustration suggestions
