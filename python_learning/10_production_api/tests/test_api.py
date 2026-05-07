"""Complete tests for the production Posts API (15+ tests)."""
import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient

POST_PAYLOAD = {
    "title": "Hello World",
    "content": "This is the first post.",
    "tags": ["python", "fastapi"],
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def create_post(client: TestClient, **kwargs: object) -> dict:  # type: ignore[type-arg]
    payload = {**POST_PAYLOAD, **kwargs}
    resp = client.post("/posts", json=payload)
    resp.raise_for_status()
    return resp.json()  # type: ignore[no-any-return]


# ---------------------------------------------------------------------------
# POST /posts
# ---------------------------------------------------------------------------


def test_create_post_returns_201(client: TestClient) -> None:
    resp = client.post("/posts", json=POST_PAYLOAD)
    assert resp.status_code == 201


def test_create_post_body_contains_all_fields(client: TestClient) -> None:
    resp = client.post("/posts", json=POST_PAYLOAD)
    data = resp.json()
    assert data["title"] == POST_PAYLOAD["title"]
    assert data["content"] == POST_PAYLOAD["content"]
    assert data["tags"] == POST_PAYLOAD["tags"]
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_create_post_invalid_empty_title(client: TestClient) -> None:
    resp = client.post("/posts", json={"title": "", "content": "x"})
    assert resp.status_code == 422


def test_create_post_missing_content(client: TestClient) -> None:
    resp = client.post("/posts", json={"title": "T"})
    assert resp.status_code == 422


def test_create_post_default_tags_empty(client: TestClient) -> None:
    resp = client.post("/posts", json={"title": "T", "content": "C"})
    assert resp.json()["tags"] == []


# ---------------------------------------------------------------------------
# GET /posts/{post_id}
# ---------------------------------------------------------------------------


def test_get_post_returns_200(client: TestClient) -> None:
    post = create_post(client)
    resp = client.get(f"/posts/{post['id']}")
    assert resp.status_code == 200


def test_get_post_returns_correct_data(client: TestClient) -> None:
    post = create_post(client, title="Specific Title")
    fetched = client.get(f"/posts/{post['id']}").json()
    assert fetched["title"] == "Specific Title"
    assert fetched["id"] == post["id"]


def test_get_post_not_found_returns_404(client: TestClient) -> None:
    resp = client.get("/posts/99999")
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# GET /posts
# ---------------------------------------------------------------------------


def test_list_posts_empty_initially(client: TestClient) -> None:
    resp = client.get("/posts")
    assert resp.status_code == 200
    data = resp.json()
    assert data["items"] == []
    assert data["total"] == 0


def test_list_posts_returns_created_posts(client: TestClient) -> None:
    create_post(client, title="Post 1")
    create_post(client, title="Post 2")
    resp = client.get("/posts")
    data = resp.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_list_posts_pagination_skip(client: TestClient) -> None:
    for i in range(5):
        create_post(client, title=f"Post {i}")
    resp = client.get("/posts?skip=3&limit=10")
    data = resp.json()
    assert data["total"] == 5
    assert len(data["items"]) == 2  # 5 - 3 = 2 remaining


def test_list_posts_pagination_limit(client: TestClient) -> None:
    for i in range(5):
        create_post(client, title=f"Post {i}")
    resp = client.get("/posts?skip=0&limit=2")
    data = resp.json()
    assert len(data["items"]) == 2


# ---------------------------------------------------------------------------
# PUT /posts/{post_id}
# ---------------------------------------------------------------------------


def test_update_post_changes_title(client: TestClient) -> None:
    post = create_post(client)
    resp = client.put(f"/posts/{post['id']}", json={"title": "Updated"})
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated"


def test_update_post_partial_preserves_other_fields(client: TestClient) -> None:
    post = create_post(client, tags=["original"])
    resp = client.put(f"/posts/{post['id']}", json={"title": "New Title"})
    data = resp.json()
    # Content should be unchanged
    assert data["content"] == POST_PAYLOAD["content"]
    # Tags should be unchanged
    assert data["tags"] == ["original"]


def test_update_post_not_found_returns_404(client: TestClient) -> None:
    resp = client.put("/posts/99999", json={"title": "X"})
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# DELETE /posts/{post_id}
# ---------------------------------------------------------------------------


def test_delete_post_returns_204(client: TestClient) -> None:
    post = create_post(client)
    resp = client.delete(f"/posts/{post['id']}")
    assert resp.status_code == 204


def test_delete_post_removes_from_list(client: TestClient) -> None:
    post = create_post(client)
    client.delete(f"/posts/{post['id']}")
    assert client.get("/posts").json()["total"] == 0


def test_delete_post_not_found_returns_404(client: TestClient) -> None:
    resp = client.delete("/posts/99999")
    assert resp.status_code == 404


def test_deleted_post_returns_404_on_get(client: TestClient) -> None:
    post = create_post(client)
    client.delete(f"/posts/{post['id']}")
    assert client.get(f"/posts/{post['id']}").status_code == 404


# ---------------------------------------------------------------------------
# Full CRUD workflow
# ---------------------------------------------------------------------------


def test_full_crud_workflow(client: TestClient) -> None:
    # Create
    post = create_post(client, title="Workflow Post")
    post_id = post["id"]

    # Read
    assert client.get(f"/posts/{post_id}").json()["title"] == "Workflow Post"

    # Update
    updated = client.put(f"/posts/{post_id}", json={"title": "Updated"}).json()
    assert updated["title"] == "Updated"

    # List
    assert client.get("/posts").json()["total"] == 1

    # Delete
    assert client.delete(f"/posts/{post_id}").status_code == 204

    # Confirm gone
    assert client.get(f"/posts/{post_id}").status_code == 404
    assert client.get("/posts").json()["total"] == 0
