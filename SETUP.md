# Local setup

Run these commands from the backend project directory.

## Backend

Use Python 3.11, create an environment, install dependencies, and configure the OpenRouter key:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set `OPENROUTER_API_KEY`. Chat uses OpenRouter's `deepseek/deepseek-v4-flash` model. Local embedding and reranker models download the first time they are used.

The app uses the PDF files already in `../knowledge_base/`. Build the local FAISS index once:

```bash
python -m scripts.ingest_pdfs
```

Start the backend:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Frontend

In a second terminal:

```bash
cd ai_tool_frontend
npm install
npm run dev
```

Open the URL printed by Vite (normally `http://localhost:5173`). Its `/api` requests proxy to the backend on port 8000.
