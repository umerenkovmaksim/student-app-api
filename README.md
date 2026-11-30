# Student App API

![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-1f4a56?style=flat-square&labelColor=13222d)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-1f4a56?style=flat-square&labelColor=13222d)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-asyncpg-1f4a56?style=flat-square&labelColor=13222d)
![Docker](https://img.shields.io/badge/Docker-Compose-1f4a56?style=flat-square&labelColor=13222d)

Async REST API built with FastAPI for Timiryazev University student services: class schedules, student and academic group management, confirmation-based auth, feedback reports, and Prometheus/Grafana observability. Powers [StudentAppBot](https://github.com/umerenkovmaksim/StudentAppBot).

## API overview

- `/schedule` — query, filter, create, update, and delete lessons (`/schedule/lessons`) and manage teachers (`/schedule/teachers`).
- `/students`, `/groups`, `/institutes` — CRUD endpoints for students, academic groups, and institutes.
- `/auth` — student confirmation flow and group leadership checks (`/auth/students/...`).
- `/feedbacks` — submit and retrieve feedback reports.
- `/metrics` — Prometheus metrics exposed via `prometheus-fastapi-instrumentator`.

Interactive OpenAPI documentation is available at `/docs` when running.

## Tech stack

- **Web & Validation:** FastAPI, Pydantic v2, Pydantic Settings, Uvicorn
- **Database & Migrations:** SQLAlchemy 2 (async), Alembic, PostgreSQL (`asyncpg`), SQLite (`aiosqlite` for tests)
- **Observability:** Prometheus, Grafana
- **Tooling & Tests:** `uv`, Ruff, Pytest, `httpx` (`ASGITransport`)
- **Schedule Utilities:** `pdfplumber`, `beautifulsoup4`, `lxml`

## Project structure

```text
src/
├── auth/        # Registration confirmation and group leadership checks
├── core/        # Base DAO abstractions
├── feedback/    # Feedback submission and retrieval
├── schedule/    # Lessons and teachers routers, models, schemas, DAO
├── students/    # Students, groups, and institutes modules
├── config.py    # Environment configuration via pydantic-settings
├── database.py  # Async SQLAlchemy engine and session setup
└── main.py      # FastAPI application and Prometheus instrumentation
alembic/         # Database migrations
tests/           # Integration tests (in-memory SQLite)
utils/           # PDF schedule parsers and data utilities
```

## Quick start

### Docker Compose

Starts the API, PostgreSQL, Adminer, Prometheus, and Grafana:

```bash
docker compose up --build
```

- **API & Swagger UI:** `http://localhost:8000/docs`
- **Adminer:** `http://localhost:8080`
- **Prometheus:** `http://localhost:9090`
- **Grafana:** `http://localhost:3000`

### Local development (`uv`)

1. Create a `.env` file in the project root with `DB_URL`:

   ```env
   DB_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/postgres
   ```

2. Install dependencies, apply migrations, and start the server:

   ```bash
   uv sync
   uv run alembic upgrade head
   uv run uvicorn src.main:app --reload
   ```

## Running tests

Integration tests run against an in-memory SQLite database (`sqlite+aiosqlite:///:memory:`):

```bash
uv run pytest
```
