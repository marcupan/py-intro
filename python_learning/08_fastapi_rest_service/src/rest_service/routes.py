"""FastAPI route definitions for the Notes API."""
from fastapi import FastAPI, HTTPException, Query

from rest_service.models import Note, NoteCreate, NotesPage, NoteUpdate
from rest_service.repository import NoteRepository

app = FastAPI(title="Notes API", version="1.0.0")
repo = NoteRepository()


@app.post("/notes", response_model=Note, status_code=201)
async def create_note(data: NoteCreate) -> Note:
    """Create a new note."""

    return repo.create(data)


@app.get("/notes/{note_id}", response_model=Note)
async def get_note(note_id: int) -> Note:
    """Return a single note by id, or 404 if not found."""

    note = repo.get(note_id)

    if note is None:
        raise HTTPException(status_code=404, detail="Not found")

    return note


@app.get("/notes", response_model=NotesPage)
async def list_notes(
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=10, ge=1, le=100),
        tag: str | None = None,
) -> NotesPage:
    """List notes with optional tag filter and pagination."""

    items, total = repo.list_notes(page, page_size, tag)

    return NotesPage(items=items, total=total, page=page, page_size=page_size)


@app.patch("/notes/{note_id}", response_model=Note)
async def update_note(note_id: int, data: NoteUpdate) -> Note:
    """Partially update a note, or 404 if not found."""

    note = repo.update(note_id, data)

    if note is None:
        raise HTTPException(status_code=404, detail="Not found")

    return note


@app.delete("/notes/{note_id}", status_code=204)
async def delete_note(note_id: int) -> None:
    """Delete a note, or 404 if not found."""

    deleted = repo.delete(note_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Note not found")
