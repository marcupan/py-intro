"""CLI entry point for task manager."""
import argparse
import sys
from pathlib import Path

from task_manager.db import TaskRepository
from task_manager.models import Status

# Default database path — override with TASK_DB env var or --db flag
DEFAULT_DB = Path.home() / ".task_manager.db"


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Simple task manager backed by SQLite")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="SQLite database path")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # add
    add_p = subparsers.add_parser("add", help="Add a new task")
    add_p.add_argument("title", help="Task title")
    add_p.add_argument("--desc", default="", help="Task description")

    # list
    list_p = subparsers.add_parser("list", help="List tasks")
    list_p.add_argument(
        "--status",
        choices=[s.value for s in Status],
        default=None,
        help="Filter by status",
    )

    # done
    done_p = subparsers.add_parser("done", help="Mark task as done")
    done_p.add_argument("id", type=int, help="Task id")

    # start
    start_p = subparsers.add_parser("start", help="Mark task as in-progress")
    start_p.add_argument("id", type=int, help="Task id")

    # delete
    delete_p = subparsers.add_parser("delete", help="Delete a task")
    delete_p.add_argument("id", type=int, help="Task id")

    args = parser.parse_args()
    repo = TaskRepository(args.db)

    if args.command == "add":
        from task_manager.models import Task

        task = repo.create(Task(title=args.title, description=args.desc))
        print(f"Created task #{task.id}: {task.title}")

    elif args.command == "list":
        status_filter = Status(args.status) if args.status else None
        tasks = repo.list_all(status_filter)
        if not tasks:
            print("No tasks found.")
        for t in tasks:
            print(f"[{t.id}] [{t.status.value:12}] {t.title}")
            if t.description:
                print(f"        {t.description}")

    elif args.command == "done":
        ok = repo.update_status(args.id, Status.DONE)
        print(f"Task #{args.id} marked as done." if ok else f"Task #{args.id} not found.")
        sys.exit(0 if ok else 1)

    elif args.command == "start":
        ok = repo.update_status(args.id, Status.IN_PROGRESS)
        print(f"Task #{args.id} started." if ok else f"Task #{args.id} not found.")
        sys.exit(0 if ok else 1)

    elif args.command == "delete":
        ok = repo.delete(args.id)
        print(f"Task #{args.id} deleted." if ok else f"Task #{args.id} not found.")
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
