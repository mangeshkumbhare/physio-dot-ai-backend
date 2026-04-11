---
description: "Add a new PDF textbook to the PhysioDotAI knowledge base. Guides through placing the file, creating sidecar metadata, running ingestion, and verifying the index was updated."
agent: "agent"
tools: [read, edit, execute, search]
argument-hint: "PDF filename (e.g. 'magee_orthopaedic.pdf') — or leave blank to scan knowledge_base/ for un-indexed PDFs"
---

You are helping the user ingest a physiotherapy PDF textbook into the PhysioDotAI knowledge base.

The ingestion pipeline is defined in [scripts/ingest_pdfs.py](../../scripts/ingest_pdfs.py).
The FAISS index lives in `data/faiss_index/`. The manifest at `data/faiss_index/manifest.json` tracks what is already indexed.
PDFs must be placed in `knowledge_base/` (not `data/raw_pdfs/`). A sidecar `.json` file with the same stem provides metadata.

---

## Step 1 — Identify the PDF

If the user provided a filename, confirm it exists in `knowledge_base/`. If not, list the PDFs currently in `knowledge_base/` and compare against `data/faiss_index/manifest.json` to identify un-indexed files.

Report: which PDF(s) will be ingested, and whether a sidecar `.json` already exists for each.

## Step 2 — Create or verify sidecar metadata

Each PDF needs a sidecar file at `knowledge_base/<stem>.json` with this exact schema:

```json
{
  "book_title": "Full title of the textbook",
  "author": "Author Name(s)"
}
```

- If the sidecar already exists, read it and confirm the values look correct.
- If it is missing, ask the user for `book_title` and `author`, then create the file.
- Use the PDF filename as a hint for the title if the user is unsure (e.g. `magee_orthopaedic.pdf` → likely "Orthopaedic Physical Assessment" by Magee).

## Step 3 — Run ingestion

Run the smart sync to ingest only new/changed PDFs:

```bash
python scripts/ingest_pdfs.py
```

Capture and show the output. Look for:
- `✓ Ingested N chunks from '<filename>'` — success
- `✗ No chunks — skipping` — PDF may be image-only or corrupt
- Any Python tracebacks — report them verbatim

If the user wants a full rebuild from scratch (e.g. after removing a PDF), use:

```bash
python scripts/ingest_pdfs.py --rebuild
```

## Step 4 — Verify

Run the status check to confirm the index was updated:

```bash
python scripts/ingest_pdfs.py --status
```

Confirm the newly ingested book appears in the manifest output. Report the total chunk count before and after.

## Step 5 — Quick smoke test (optional)

If the user wants to verify the content is retrievable, run a quick CLI query related to the book's subject:

```bash
python scripts/cli.py --query "What is [a core concept from this book]?"
```

Check that the answer cites the newly added book in its citations.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `No chunks — skipping` | PDF may be image-only. Try opening it in a viewer to check if text is selectable. |
| `Pydantic validation error` on startup | `.env` is missing or incomplete. Check `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, etc. |
| `faiss_index/` missing or empty | Run `python scripts/ingest_pdfs.py --rebuild` to recreate from scratch. |
| Embedding errors / Azure 401 | Azure credentials in `.env` are invalid or expired. |
| Book ingested but not cited in answers | `RERANK_TOP_K` may be too low; or the query doesn't match the book's content closely enough. |
