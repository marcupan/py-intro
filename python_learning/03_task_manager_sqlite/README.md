# Project 03: Task Manager (SQLite)

A CRUD command-line task manager backed by SQLite, using Python's stdlib `sqlite3` module.

## What You'll Build

A `tasks` CLI that stores tasks in a local SQLite database:

```
tasks add "Buy groceries" --desc "Milk, eggs, bread"
tasks list
tasks list --status in_progress
tasks done 1
tasks delete 2
```

## Concepts Covered

| Concept | Python API |
|---|---|
| SQLite database | `sqlite3.connect()`, `cursor.execute()` |
| Connection lifecycle | `contextlib.contextmanager` |
| Row mapping | `sqlite3.Row` (dict-like access) |
| Enums | `enum.Enum` |
| Dataclasses | `@dataclass`, `field(default_factory=...)` |
| Date serialization | `datetime.isoformat()`, `datetime.fromisoformat()` |

## Setup

```bash
uv sync
```

## Usage

```bash
uv run tasks add "Write tests" --desc "Cover all edge cases"
uv run tasks list
uv run tasks list --status todo
uv run tasks done 1
uv run tasks delete 1
```

## What to Implement

Open `src/task_manager/db.py` and implement all `# TODO` blocks in `TaskRepository`:

1. **`_init_db`** — create the `tasks` table with `CREATE TABLE IF NOT EXISTS`
2. **`create`** — `INSERT INTO tasks`, return the task with `id` set
3. **`get_by_id`** — `SELECT` by id, return `Task` or `None`
4. **`list_all`** — `SELECT` all, with optional `WHERE status = ?` filter
5. **`update_status`** — `UPDATE` status, return `True` if row existed
6. **`delete`** — `DELETE` by id, return `True` if row existed
7. **`_row_to_task`** — convert a `sqlite3.Row` to a `Task` dataclass

The models (`models.py`) and CLI (`cli.py`) are complete — implement only the database layer.

## Running Tests

```bash
uv run pytest
uv run pytest -v
```

All tests use an in-memory SQLite database (`:memory:`) — no files created on disk.

## Key Takeaways

- `sqlite3.Row` with `conn.row_factory = sqlite3.Row` gives column-name access: `row["title"]`
- Use `contextmanager` to guarantee `commit()`/`rollback()`/`close()` even when exceptions occur
- `cursor.lastrowid` gives the auto-incremented id after an `INSERT`
- `cursor.rowcount` tells you how many rows were affected — useful for checking if an update/delete hit anything
- Storing `datetime` as ISO 8601 strings (`datetime.isoformat()`) is the standard SQLite pattern
