"""Task model definitions."""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Status(Enum):
    """Task lifecycle states."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


@dataclass
class Task:
    """Represents a single task."""

    title: str
    description: str = ""
    status: Status = Status.TODO
    created_at: datetime = field(default_factory=datetime.now)
    id: int | None = None
