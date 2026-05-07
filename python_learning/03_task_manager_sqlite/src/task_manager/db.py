"""SQLite database operations for task manager."""
import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from task_manager.models import Status, Task

CREATE_TABLE_SQL = (
    "CREATE TABLE IF NOT EXISTS tasks ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
    "title TEXT NOT NULL, "
    "description TEXT DEFAULT '', "
    "status TEXT DEFAULT 'todo', "
    "created_at TEXT)"
)

CREATE_TASK_SQL = "INSERT INTO tasks (title, description, status, created_at) VALUES (?, ?, ?, ?)"


class TaskRepository:
    """Manages Task storage in SQLite."""

    def __init__(self, db_path: Path | str = ":memory:") -> None:
        self._conn = sqlite3.connect(str(db_path))
        self._conn.row_factory = sqlite3.Row
        self._init_db()

    @contextmanager
    def _connection(self) -> Generator[sqlite3.Connection, None, None]:
        """Context manager for database connections.

        Commits on success, rolls back on any exception.
        """

        try:
            yield self._conn
            self._conn.commit()
        except Exception:
            self._conn.rollback()
            raise

    def _init_db(self) -> None:
        """Create the tasks table if it does not exist."""

        with self._connection() as conn:
            conn.execute(CREATE_TABLE_SQL)

    def create(self, task: Task) -> Task:
        """Insert a new task and return it with the database-assigned id set.

        Args:
            task: Task to insert (id should be None)

        Returns:
            The same task with id populated from lastrowid.
        """

        with self._connection() as conn:
            cursor = conn.execute(
                CREATE_TASK_SQL,
                (task.title, task.description, task.status.value, task.created_at.isoformat())
            )
            task.id = cursor.lastrowid

        return task

    def get_by_id(self, task_id: int) -> Task | None:
        """Fetch a single task by id.

        Returns:
            Task if found, None if no task has that id.
        """

        with self._connection() as conn:
            cursor = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            row = cursor.fetchone()

            if row is None:
                return None

            return self._row_to_task(row)

    def list_all(self, status: Status | None = None) -> list[Task]:
        """Return all tasks, optionally filtered by status.

        Args:
            status: If provided, only return tasks with this status.
        """

        with self._connection() as conn:
            query = "SELECT * FROM tasks"

            if status is None:
                cursor = conn.execute(query)
            else:
                query = f"{query} WHERE status = ?"

                cursor = conn.execute(query, (status.value,))

            rows = cursor.fetchall()

            return [self._row_to_task(row) for row in rows]

    def update_status(self, task_id: int, status: Status) -> bool:
        """Update the status of a task.

        Returns:
            True if the task existed and was updated, False if task_id not found.
        """

        with self._connection() as conn:
            cursor = conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status.value, task_id))

            return cursor.rowcount > 0

    def delete(self, task_id: int) -> bool:
        """Delete a task by id.

        Returns:
            True if the task existed and was deleted, False otherwise.
        """
        # TODO: DELETE FROM tasks WHERE id = ?
        # Steps:
        #   1. cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        #   2. Return cursor.rowcount > 0
        #
        # YOUR CODE HERE

        with self._connection() as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

            return cursor.rowcount > 0

    @staticmethod
    def _row_to_task(row: sqlite3.Row) -> Task:
        """Convert a sqlite3.Row to a Task dataclass instance.

        sqlite3.Row supports column-name access: row["id"], row["title"], etc.
        """

        return Task(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            status=Status(row["status"]),
            created_at=datetime.fromisoformat(row["created_at"]),
        )
