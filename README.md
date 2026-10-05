# Guidely

Guidely is an internal knowledge assistant that helps users find information from a collection of documents using semantic search and AI-generated answers.

Instead of manually searching through policies, guides, manuals, and FAQs, users can ask questions in plain language and receive a concise answer together with the sources used to produce it.

## How It Works

Guidely follows a simple Retrieval-Augmented Generation (RAG) pipeline:

```text
Documents
   ↓
Extract text
   ↓
Split into chunks
   ↓
Create embeddings
   ↓
Store in vector database
   ↓
User asks a question
   ↓
Semantic search
   ↓
Retrieve relevant chunks
   ↓
LLM generates an answer
   ↓
Answer + Sources
```

## Main Features

* Upload and process documents
* Split documents into searchable chunks
* Generate and store vector embeddings
* Search documents using semantic similarity
* Generate concise answers using an LLM
* Display the documents and snippets used as sources
* Re-index documents when their content changes
* Handle errors such as empty queries, missing API keys, and unavailable results
* Track basic system metrics such as latency and embedding cache usage

## Technology Stack

### Frontend

* React
* Vite
* JavaScript

### Backend

* Python
* FastAPI

### AI & Search

* OpenAI or another compatible embedding/LLM provider
* FAISS or another vector database

## Project Structure

```text
guidely/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── App.jsx
│
├── backend/
│   ├── main.py
│   ├── routes/
│   │   ├── documents.py
│   │   └── search.py
│   ├── services/
│   ├── models/
│   │   └── record.py
│   └── data/
│       └── sample-docs/
│
├── requirements.txt
├── README.md
└── .env
```

## Running the Tests

The backend tests run from inside `backend/`:

```bash
cd backend
python -m pytest tests -q
```

## Sample Dataset

The project will include at least five sample documents for testing, covering topics such as:

* Company policies
* Frequently asked questions
* Employee guides
* Security guidelines
* General procedures

Sample documents will be stored in:

```text
backend/data/sample-docs/
```

## Setup

### Backend

Create and activate a Python virtual environment:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file with your provider credentials:

```bash
Copy-Item .env.example .env
```

```env
GEMINI_API_KEY=your_gemini_api_key_here
GUIDELY_LOCAL_EMBEDDINGS=1
```

The backend supports two answer providers. Gemini is used when
`GEMINI_API_KEY` is set, otherwise OpenAI is used if `OPENAI_API_KEY` is set.
Set `GUIDELY_LLM_PROVIDER` to `gemini`, `openai` or `local` to force one.

Gemini has no OpenAI-compatible embeddings endpoint, so embeddings fall back
to local hashed vectors when `GUIDELY_LOCAL_EMBEDDINGS=1`. Those vectors are
deterministic and good enough for retrieval and demos, but a real embedding
model gives better semantic matching. If `GUIDELY_FALLBACK_LOCAL=1`, provider
failures degrade to extractive local answers instead of returning an error.

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Run this from inside `backend/`, because the services store their data
(`data/index.faiss`, `data/uploads/`, `data/logs/`) relative to the current
working directory. The API then serves on http://127.0.0.1:8000.

> Do not use `python -m http.server` for the backend. A static file server
> rejects `POST` with `501 Unsupported method`, which is not an API.

### Frontend

Install the frontend dependencies:

```bash
cd frontend
npm install
```

Start the development server:

```bash
npm run dev
```

## Security

API keys and other sensitive credentials must not be hardcoded in the source code.

Use environment variables or a `.env` file and make sure `.env` is included in `.gitignore`.

## Testing & Metrics

Guidely will be evaluated using the following metrics:

| Metric                        |                       Target |
| ----------------------------- | ---------------------------: |
| Retrieval@3                   |                        ≥ 80% |
| Answer reference coverage     |                        ≥ 90% |
| Median latency                |                  < 3 seconds |
| P95 latency                   |                  < 5 seconds |
| Embedding cache effectiveness | 100% for unchanged documents |
| Source precision              |                        ≥ 80% |

The final README will be updated with the actual results after testing.

## Project Status

🚧 **In development**

The project is being built incrementally, starting with document processing, embeddings, and semantic retrieval before connecting the complete frontend and AI answer-generation pipeline.

## Goal

The goal of Guidely is to provide a simple and reliable way for users to ask questions about a known collection of documents while always being able to see where the information came from.
