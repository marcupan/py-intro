# 10 Production API

A production-grade REST API demonstrating patterns used in real Python services: **FastAPI** + **SQLAlchemy async** + **Redis caching** + **Docker**.

## What it demonstrates

- Async SQLAlchemy ORM with `aiosqlite` for local dev and swappable for PostgreSQL in prod
- Repository pattern separating persistence logic from HTTP routes
- Redis cache-aside pattern: read from cache, fall back to DB, write back
- Pydantic v2 with `from_attributes=True` for ORM→schema serialisation
- FastAPI dependency injection (`Depends`) for session and repository wiring
- Alembic-ready database setup (`init_db` via `Base.metadata.create_all`)
- Multi-stage Docker build with `uv`
- Test isolation: in-memory SQLite + mocked Redis — no external services in CI

## Tech stack

| Layer | Technology |
|---|---|
| HTTP framework | FastAPI 0.110+ |
| ORM | SQLAlchemy 2.0 async |
| Database (dev) | SQLite + aiosqlite |
| Database (prod) | PostgreSQL (swap `DATABASE_URL`) |
| Cache | Redis 7 via redis-py async |
| Validation | Pydantic v2 |
| Config | pydantic-settings |
| Server | uvicorn |
| Tests | pytest + pytest-asyncio + httpx |
| Container | Docker + docker-compose |

## Project structure

```
10_production_api/
├── pyproject.toml
├── Dockerfile
├── docker-compose.yml
├── README.md
├── src/
│   └── production_api/
│       ├── config.py        ← pydantic-settings (complete)
│       ├── database.py      ← SQLAlchemy async engine/session (complete)
│       ├── models.py        ← ORM models (complete)
│       ├── schemas.py       ← Pydantic schemas (complete)
│       ├── cache.py         ← Redis layer (implement TODOs)
│       ├── repository.py    ← DB CRUD (implement TODOs)
│       └── routes.py        ← FastAPI endpoints (implement TODOs)
└── tests/
    ├── conftest.py          ← in-memory DB + mocked Redis
    └── test_api.py          ← 20+ tests
```

## Getting started

### Local (no Docker)

```bash
# Install dependencies
uv sync --dev

# Run tests (all fail until TODOs are filled in)
uv run pytest -v

# Start the API server
uv run uvicorn production_api.routes:app --reload
# Swagger UI: http://localhost:8000/docs
```

### With Docker

```bash
docker compose up --build
# API: http://localhost:8000
# Redis: localhost:6379
```

## API endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/posts` | Create a post |
| `GET` | `/posts/{id}` | Get post (cache-first) |
| `GET` | `/posts` | List posts with pagination |
| `PUT` | `/posts/{id}` | Partial update |
| `DELETE` | `/posts/{id}` | Delete |

### Example

```bash
# Create
curl -X POST http://localhost:8000/posts \
  -H "Content-Type: application/json" \
  -d '{"title": "Hello", "content": "World", "tags": ["python"]}'

# List
curl http://localhost:8000/posts?skip=0&limit=10
```

## Architecture decisions

### Cache-aside over write-through
Cache is populated lazily on first read. This avoids caching data that is never requested and keeps the write path simple. TTL-based expiry handles stale data.

### Repository pattern
`PostRepository` takes an `AsyncSession` injected per-request. This makes it trivial to swap the session in tests without monkey-patching global state.

### Pydantic `from_attributes=True`
SQLAlchemy ORM objects are converted to Pydantic schemas via `PostResponse.model_validate(orm_obj)`. No manual field mapping required.

### In-memory SQLite for tests
Tests use `sqlite+aiosqlite:///:memory:` with the same ORM models. Tables are created once per session, then truncated between tests. No Docker, no migrations needed in CI.

## JS → Python mapping

```ts
// Express + Prisma
const post = await prisma.post.create({ data });
res.status(201).json(post);
```

```python
# FastAPI + SQLAlchemy async
@app.post("/posts", response_model=PostResponse, status_code=201)
async def create_post(data: PostCreate, repo: PostRepository = Depends(get_repo)):
    post = await repo.create(data)
    return PostResponse.model_validate(post)
```
