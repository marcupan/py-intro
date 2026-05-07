"""Tests for task_manager.db.TaskRepository.

These tests are COMPLETE — implement the TODO blocks in db.py to make them pass.
"""
import pytest

from task_manager.db import TaskRepository
from task_manager.models import Status, Task


# ---------------------------------------------------------------------------
# create
# ---------------------------------------------------------------------------


def test_create_task(repo: TaskRepository) -> None:
    """Creating a task returns a Task object with the correct title."""
    task = repo.create(Task(title="Write tests"))
    assert task.title == "Write tests"


def test_create_sets_id(repo: TaskRepository) -> None:
    """After creation, task.id is set to a non-None integer."""
    task = repo.create(Task(title="Write tests"))
    assert task.id is not None
    assert isinstance(task.id, int)


def test_create_default_status(repo: TaskRepository) -> None:
    """New tasks default to Status.TODO."""
    task = repo.create(Task(title="Default status task"))
    assert task.status == Status.TODO


# ---------------------------------------------------------------------------
# get_by_id
# ---------------------------------------------------------------------------


def test_get_by_id_existing(repo: TaskRepository) -> None:
    """get_by_id returns the correct task for a known id."""
    created = repo.create(Task(title="Find me"))
    assert created.id is not None

    fetched = repo.get_by_id(created.id)
    assert fetched is not None
    assert fetched.title == "Find me"
    assert fetched.id == created.id


def test_get_by_id_not_found(repo: TaskRepository) -> None:
    """get_by_id returns None for an id that does not exist."""
    result = repo.get_by_id(9999)
    assert result is None


# ---------------------------------------------------------------------------
# list_all
# ---------------------------------------------------------------------------


def test_list_all_empty(repo: TaskRepository) -> None:
    """Empty repository returns empty list."""
    assert repo.list_all() == []


def test_list_all_multiple(repo: TaskRepository) -> None:
    """list_all returns all tasks when no filter is applied."""
    repo.create(Task(title="Task A"))
    repo.create(Task(title="Task B"))
    repo.create(Task(title="Task C"))

    tasks = repo.list_all()
    assert len(tasks) == 3


def test_list_filter_by_status(repo: TaskRepository) -> None:
    """list_all with status filter returns only matching tasks."""
    t1 = repo.create(Task(title="Todo task"))
    t2 = repo.create(Task(title="Done task"))

    assert t1.id is not None
    assert t2.id is not None

    repo.update_status(t2.id, Status.DONE)

    todo_tasks = repo.list_all(status=Status.TODO)
    done_tasks = repo.list_all(status=Status.DONE)

    assert len(todo_tasks) == 1
    assert todo_tasks[0].title == "Todo task"
    assert len(done_tasks) == 1
    assert done_tasks[0].title == "Done task"


# ---------------------------------------------------------------------------
# update_status
# ---------------------------------------------------------------------------


def test_update_status(repo: TaskRepository) -> None:
    """update_status changes the task's status in the database."""
    task = repo.create(Task(title="Start me"))
    assert task.id is not None

    result = repo.update_status(task.id, Status.IN_PROGRESS)
    assert result is True

    updated = repo.get_by_id(task.id)
    assert updated is not None
    assert updated.status == Status.IN_PROGRESS


def test_update_nonexistent_returns_false(repo: TaskRepository) -> None:
    """update_status returns False when the task id does not exist."""
    result = repo.update_status(9999, Status.DONE)
    assert result is False


# ---------------------------------------------------------------------------
# delete
# ---------------------------------------------------------------------------


def test_delete_task(repo: TaskRepository) -> None:
    """delete removes the task from the database."""
    task = repo.create(Task(title="Delete me"))
    assert task.id is not None

    result = repo.delete(task.id)
    assert result is True

    assert repo.get_by_id(task.id) is None


def test_delete_nonexistent_returns_false(repo: TaskRepository) -> None:
    """delete returns False when the task id does not exist."""
    result = repo.delete(9999)
    assert result is False


# ---------------------------------------------------------------------------
# id uniqueness
# ---------------------------------------------------------------------------


def test_create_multiple_unique_ids(repo: TaskRepository) -> None:
    """Each created task receives a unique auto-incremented id."""
    tasks = [repo.create(Task(title=f"Task {i}")) for i in range(5)]
    ids = [t.id for t in tasks]
    assert len(set(ids)) == 5  # all ids are distinct
    assert all(id_ is not None for id_ in ids)


# ---------------------------------------------------------------------------
# round-trip
# ---------------------------------------------------------------------------


def test_round_trip_description_and_status(repo: TaskRepository) -> None:
    """All fields survive a create → get_by_id round trip."""
    task = repo.create(Task(title="Full task", description="Some details"))
    assert task.id is not None
    repo.update_status(task.id, Status.IN_PROGRESS)

    fetched = repo.get_by_id(task.id)
    assert fetched is not None
    assert fetched.title == "Full task"
    assert fetched.description == "Some details"
    assert fetched.status == Status.IN_PROGRESS
