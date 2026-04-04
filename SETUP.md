# 🚀 Setup Instructions

## Clone Repo
git clone https://github.com/mangeshkumbhare/physio-dot-ai-backend.git
cd physio-dot-ai-backend

## Backend Setup
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

## Environment Setup
Create .env file: 
copy .env.example.OG

## Add PDFs
Place PDFs in knowledge_base folder

## Generate Index
python scripts/ingest_pdfs.py

## Run Backend
uvicorn app.main:app --reload

## Frontend Setup
cd frontend
npm install
npm run dev

Open: http://localhost:5173 

Till this step is MUST
--------------
Below here is optional

STEP 12: Enable CORS (if not already) 
In FastAPI: 
from fastapi.middleware.cors import CORSMiddleware 
app.add_middleware( 
CORSMiddleware, 
allow_origins=["*"], 
allow_credentials=True, 
allow_methods=["*"], 
allow_headers=["*"], 
) 
FINAL FLOW :-
Run in 2 terminals: 
Terminal 1 (backend) 
uvicorn app.main:app --reload 
Terminal 2 (frontend) 
cd frontend 
npm run dev
