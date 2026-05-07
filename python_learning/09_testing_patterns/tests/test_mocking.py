"""Demonstrates unittest.mock patterns: MagicMock, patch, side_effect."""
from unittest.mock import MagicMock, call, patch

import pytest

from testing_patterns.examples import UserService


# ---------------------------------------------------------------------------
# Basic MagicMock usage
# ---------------------------------------------------------------------------


def test_get_user_calls_fetch_with_correct_path() -> None:
    client = MagicMock()
    client.fetch.return_value = {"id": 1, "name": "Alice"}

    service = UserService(client)
    result = service.get_user(1)

    client.fetch.assert_called_once_with("/users/1")
    assert result["name"] == "Alice"


def test_get_user_returns_api_response() -> None:
    client = MagicMock()
    expected = {"id": 5, "name": "Carol", "email": "carol@example.com"}
    client.fetch.return_value = expected

    service = UserService(client)
    result = service.get_user(5)

    assert result == expected


# ---------------------------------------------------------------------------
# assert_called_with and call_count
# ---------------------------------------------------------------------------


def test_create_user_calls_post_with_correct_payload() -> None:
    client = MagicMock()
    client.post.return_value = {"id": 10, "name": "Dave", "email": "dave@x.com"}

    service = UserService(client)
    service.create_user("Dave", "dave@x.com")

    client.post.assert_called_once_with(
        "/users", {"name": "Dave", "email": "dave@x.com"}
    )


def test_multiple_get_user_calls_tracked() -> None:
    client = MagicMock()
    client.fetch.return_value = {"id": 1, "name": "X"}

    service = UserService(client)
    service.get_user(1)
    service.get_user(2)
    service.get_user(3)

    assert client.fetch.call_count == 3
    client.fetch.assert_any_call("/users/2")


# ---------------------------------------------------------------------------
# Invalid input — no mock needed
# ---------------------------------------------------------------------------


def test_create_user_raises_on_invalid_email() -> None:
    client = MagicMock()
    service = UserService(client)

    with pytest.raises(ValueError, match="Invalid email"):
        service.create_user("Dave", "not-an-email")

    # API must NOT be called when validation fails
    client.post.assert_not_called()


# ---------------------------------------------------------------------------
# side_effect — simulate errors from the dependency
# ---------------------------------------------------------------------------


def test_get_user_propagates_api_exception() -> None:
    client = MagicMock()
    client.fetch.side_effect = ConnectionError("network down")

    service = UserService(client)

    with pytest.raises(ConnectionError, match="network down"):
        service.get_user(99)


def test_fetch_side_effect_sequence() -> None:
    """side_effect as a list returns values one-by-one."""
    client = MagicMock()
    client.fetch.side_effect = [
        {"id": 1, "name": "First"},
        {"id": 2, "name": "Second"},
    ]

    service = UserService(client)
    r1 = service.get_user(1)
    r2 = service.get_user(2)

    assert r1["name"] == "First"
    assert r2["name"] == "Second"


# ---------------------------------------------------------------------------
# patch.object — replace an attribute on a real object temporarily
# ---------------------------------------------------------------------------


def test_patch_object_replaces_method() -> None:
    client = MagicMock()
    service = UserService(client)

    with patch.object(client, "fetch", return_value={"id": 42, "name": "Patched"}):
        result = service.get_user(42)

    assert result["name"] == "Patched"
