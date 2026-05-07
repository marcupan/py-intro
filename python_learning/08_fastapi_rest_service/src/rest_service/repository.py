"""In-memory note repository."""
from datetime import datetime, timezone

from rest_service.models import Note, NoteCreate, NoteUpdate


class NoteRepository:
    def __init__(self) -> None:
        self._notes: dict[int, Note] = {}
        self._next_id: int = 1

    def create(self, data: NoteCreate) -> Note:
        """Create a new note with auto-incremented id and return it."""

        now = datetime.now(timezone.utc)

        note = Note(
            id=self._next_id,
            title=data.title,
            content=data.content,
            tags=data.tags,
            created_at=now,
            updated_at=now,
        )

        self._notes[note.id] = note

        self._next_id += 1

        return note

    def get(self, note_id: int) -> Note | None:
        """Return the note with the given id, or None if not found."""

        return self._notes.get(note_id)

    def list_notes(
            self,
            page: int = 1,
            page_size: int = 10,
            tag: str | None = None,
    ) -> tuple[list[Note], int]:
        """
        Return (paginated_notes, total_count), optionally filtered by tag.

        Args:
            page: 1-indexed page number.
            page_size: Number of items per page.
            tag: If provided, only return notes that contain this tag.

        Returns:
            Tuple of (page_items, total_matching_count).
        """

        notes = list(self._notes.values())

        if tag is not None:
            notes = [n for n in notes if tag in n.tags]

        total = len(notes)

        start = (page - 1) * page_size
        end = start + page_size

        return notes[start:end], total

    def update(self, note_id: int, data: NoteUpdate) -> Note | None:
        """
        Partially update a note — only update fields that are not None.

        Args:
            note_id: ID of the note to update.
            data: Fields to update (None means "leave unchanged").

        Returns:
            Updated Note, or None if the note does not exist.
        """

        note = self._notes.get(note_id)

        if note is None:
            return None

        updated_fields = data.model_dump(exclude_none=True)

        updated = note.model_copy(update={
            **updated_fields,
            "updated_at": datetime.now(timezone.utc)
        })

        self._notes[note_id] = updated

        return updated

    def delete(self, note_id: int) -> bool:
        """
        Delete the note with the given id.

        Returns:
            True if deleted, False if the note was not found.
        """

        if note_id in self._notes:
            del self._notes[note_id]

            return True

        return False
