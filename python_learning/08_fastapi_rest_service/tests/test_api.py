"""Complete tests for the Notes REST API."""
import pytest
from fastapi.testclient import TestClient


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

NOTE_PAYLOAD = {"title": "My Note", "content": "Some content here.", "tags": ["python"]}


def create_note(client: TestClient, **kwargs: object) -> dict:  # type: ignore[type-arg]
    payload = {**NOTE_PAYLOAD, **kwargs}
    resp = client.post("/notes", json=payload)
    resp.raise_for_status()
    return resp.json()  # type: ignore[no-any-return]


# ---------------------------------------------------------------------------
# POST /notes
# ---------------------------------------------------------------------------


def test_create_note_returns_201(client: TestClient) -> None:
    resp = client.post("/notes", json=NOTE_PAYLOAD)
    assert resp.status_code == 201


def test_create_note_body_fields(client: TestClient) -> None:
    resp = client.post("/notes", json=NOTE_PAYLOAD)
    data = resp.json()
    assert data["title"] == NOTE_PAYLOAD["title"]
    assert data["content"] == NOTE_PAYLOAD["content"]
    assert data["tags"] == NOTE_PAYLOAD["tags"]
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_create_note_invalid_empty_title(client: TestClient) -> None:
    resp = client.post("/notes", json={"title": "", "content": "x"})
    assert resp.status_code == 422


def test_create_note_missing_content(client: TestClient) -> None:
    resp = client.post("/notes", json={"title": "T"})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# GET /notes/{note_id}
# ---------------------------------------------------------------------------


def test_get_note_existing(client: TestClient) -> None:
    note = create_note(client)
    resp = client.get(f"/notes/{note['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == note["id"]


def test_get_note_not_found_404(client: TestClient) -> None:
    resp = client.get("/notes/9999")
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# GET /notes
# ---------------------------------------------------------------------------


def test_list_notes_empty(client: TestClient) -> None:
    resp = client.get("/notes")
    assert resp.status_code == 200
    data = resp.json()
    assert data["items"] == []
    assert data["total"] == 0


def test_list_notes_returns_created_notes(client: TestClient) -> None:
    create_note(client, title="Note 1")
    create_note(client, title="Note 2")
    resp = client.get("/notes")
    data = resp.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_list_notes_pagination(client: TestClient) -> None:
    for i in range(5):
        create_note(client, title=f"Note {i}")
    resp = client.get("/notes?page=1&page_size=2")
    data = resp.json()
    assert data["total"] == 5
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["page_size"] == 2


def test_list_notes_second_page(client: TestClient) -> None:
    for i in range(5):
        create_note(client, title=f"Note {i}")
    resp = client.get("/notes?page=2&page_size=2")
    data = resp.json()
    assert len(data["items"]) == 2


def test_list_notes_filter_by_tag(client: TestClient) -> None:
    create_note(client, tags=["python"])
    create_note(client, tags=["rust"])
    create_note(client, tags=["python", "numpy"])
    resp = client.get("/notes?tag=python")
    data = resp.json()
    assert data["total"] == 2
    for item in data["items"]:
        assert "python" in item["tags"]


# ---------------------------------------------------------------------------
# PATCH /notes/{note_id}
# ---------------------------------------------------------------------------


def test_update_note_partial(client: TestClient) -> None:
    note = create_note(client)
    resp = client.patch(f"/notes/{note['id']}", json={"title": "Updated Title"})
    assert resp.status_code == 200
    updated = resp.json()
    assert updated["title"] == "Updated Title"
    # Content must remain unchanged
    assert updated["content"] == NOTE_PAYLOAD["content"]


def test_update_note_updated_at_changes(client: TestClient) -> None:
    note = create_note(client)
    original_updated_at = note["updated_at"]
    import time; time.sleep(0.01)  # ensure timestamp differs
    resp = client.patch(f"/notes/{note['id']}", json={"content": "New content"})
    assert resp.json()["updated_at"] != original_updated_at


def test_update_note_not_found_404(client: TestClient) -> None:
    resp = client.patch("/notes/9999", json={"title": "x"})
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# DELETE /notes/{note_id}
# ---------------------------------------------------------------------------


def test_delete_note(client: TestClient) -> None:
    note = create_note(client)
    resp = client.delete(f"/notes/{note['id']}")
    assert resp.status_code == 204


def test_delete_note_removes_from_list(client: TestClient) -> None:
    note = create_note(client)
    client.delete(f"/notes/{note['id']}")
    resp = client.get("/notes")
    assert resp.json()["total"] == 0


def test_delete_note_not_found_404(client: TestClient) -> None:
    resp = client.delete("/notes/9999")
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Full CRUD workflow
# ---------------------------------------------------------------------------


def test_full_crud_workflow(client: TestClient) -> None:
    # Create
    note = create_note(client, title="Workflow Test")
    note_id = note["id"]

    # Read
    fetched = client.get(f"/notes/{note_id}").json()
    assert fetched["title"] == "Workflow Test"

    # Update
    updated = client.patch(f"/notes/{note_id}", json={"title": "Updated"}).json()
    assert updated["title"] == "Updated"

    # Confirm list
    listed = client.get("/notes").json()
    assert listed["total"] == 1

    # Delete
    client.delete(f"/notes/{note_id}")

    # Confirm gone
    assert client.get(f"/notes/{note_id}").status_code == 404
    assert client.get("/notes").json()["total"] == 0
