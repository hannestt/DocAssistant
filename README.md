# DocAssistant

An AI-powered assistant for conversing with documents (PDF, Word, Excel, CSV) and performing data analysis on spreadsheets.

## Architecture

Multi-agent system built with LangGraph, backed by vector search (Qdrant) and graph retrieval (Neo4j), with a secure code execution sandbox (E2B).

## Repository Structure

```
DocAssistant/
├── app/                  # Production code
│   ├── backend/          # FastAPI, Celery workers, LangGraph agents
│   ├── frontend/         # Next.js application
│   └── infra/            # Docker Compose, Nginx configs
├── practice/             # Learning notebooks (one folder per day)
│   └── day-01/
├── .github/
│   └── workflows/
│       ├── practice.yml  # CI for practice/* branches
│       ├── dev.yml       # CI for develop branch
│       └── deploy.yml    # CD to EC2 on main
└── README.md
```

## Branch Strategy

```
main          ← production only, protected
  └── develop ← integration branch
        ├── feature/<name>     ← feature work
        └── practice/day-XX   ← never merges up
```

## Commit Convention

- `feat:` — new production feature
- `fix:` — bug fix
- `learn:` — practice/notebook work
- `chore:` — config, deps, infra

## Tech Stack

- **LLM:** Claude API (claude-sonnet-4-20250514)
- **Agents:** LangGraph
- **Vector DB:** Qdrant (self-hosted, AWS us-east-1)
- **Graph DB:** Neo4j Community Edition (self-hosted, AWS us-east-1)
- **Embeddings:** sentence-transformers (BAAI/bge-large-en-v1.5)
- **Code Sandbox:** E2B
- **Backend:** FastAPI + Celery + Redis
- **Database:** PostgreSQL
- **Frontend:** Next.js + Vercel AI SDK + AG Grid + Plotly.js
- **Infrastructure:** AWS EC2 (Docker Compose), S3, CloudFront, Cognito
