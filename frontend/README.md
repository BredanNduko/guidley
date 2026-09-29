# Guidely Frontend

React + Vite frontend for the Guidely internal knowledge assistant.
It talks to the existing FastAPI backend - there is no mock data anywhere.

## Run

```bash
cd frontend
npm install
npm run dev
```

Opens on http://localhost:5173

## Backend URL

Defaults to `http://127.0.0.1:8000`. To override, copy `.env.example` to `.env`:

```
VITE_API_URL=http://127.0.0.1:8000
```

## Pages

- `/` - Ask Guidely: question input, loading state, answer, expandable sources,
  example questions, friendly error handling with retry.
- `/admin` - document list, upload (.txt), delete with confirmation, re-index,
  system status from `/health`, and metrics from `/metrics`.

## Structure

```
src/
  components/   Header, SearchBar, AnswerCard, SourceCard, LoadingState,
                ErrorMessage, DocumentCard, UploadDocument, MetricsCard
  pages/        SearchPage, AdminPage
  services/     api.js (single place for all HTTP calls)
  App.jsx
  main.jsx
  index.css
```

## CORS

`backend/main.py` includes `CORSMiddleware` allowing `http://localhost:5173`
and `http://127.0.0.1:5173`.
