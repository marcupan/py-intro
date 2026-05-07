# 08 FastAPI REST Service

A CRUD REST API for notes built with **FastAPI** and **Pydantic v2**.

## What you will learn

| Concept | Where |
|---|---|
| FastAPI app creation and routing | `routes.py` |
| Pydantic v2 models and validation | `models.py` |
| HTTP status codes (201, 204, 404, 422) | `routes.py` |
| Query parameters with validation | `Query(ge=1, le=100)` |
| Partial updates with `model_copy` | `repository.py` |
| In-memory repository pattern | `repository.py` |
| `TestClient` for synchronous API tests | `tests/` |
| `autouse` fixtures for test isolation | `conftest.py` |

## Project structure

```
08_fastapi_rest_service/
├── pyproject.toml
├── README.md
├── src/
│   └── rest_service/
│       ├── __init__.py
│       ├── models.py        ← complete — Pydantic schemas
│       ├── repository.py    ← implement the TODO blocks
│       └── routes.py        ← implement the TODO blocks
└── tests/
    ├── conftest.py
    └── test_api.py          ← complete — 16+ tests
```

## Getting started

```bash
uv sync --dev
uv run pytest

# Run the API server
uv run uvicorn rest_service.routes:app --reload
# Open http://localhost:8000/docs for interactive Swagger UI
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/notes` | Create a note |
| `GET` | `/notes/{id}` | Get a note by id |
| `GET` | `/notes` | List notes (pagination + tag filter) |
| `PATCH` | `/notes/{id}` | Partial update |
| `DELETE` | `/notes/{id}` | Delete |

## JS → Python mapping

```ts
// Express + Zod
app.post("/notes", async (req, res) => {
  const data = noteSchema.parse(req.body);
  const note = await repo.create(data);
  res.status(201).json(note);
});
```

```python
# FastAPI — Pydantic validates automatically
@app.post("/notes", response_model=Note, status_code=201)
async def create_note(data: NoteCreate) -> Note:
    return repo.create(data)
```

## Key takeaways

- FastAPI uses Python type hints as the single source of truth for validation, serialisation, and OpenAPI docs.
- `response_model=` controls what is returned (can differ from the internal representation).
- Pydantic v2 `model_copy(update={...})` is the idiomatic way to do immutable partial updates.
- `TestClient` wraps the ASGI app — no running server needed in tests.
