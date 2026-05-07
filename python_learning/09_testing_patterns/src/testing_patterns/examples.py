"""Example code for testing pattern demonstrations."""
import asyncio
from pathlib import Path


class UserService:
    """Service that depends on an external API client — good for mocking demos."""

    def __init__(self, api_client: object) -> None:
        self.api_client = api_client

    def get_user(self, user_id: int) -> dict[str, object]:
        return self.api_client.fetch(f"/users/{user_id}")  # type: ignore[union-attr]

    def create_user(self, name: str, email: str) -> dict[str, object]:
        if not email or "@" not in email:
            raise ValueError(f"Invalid email: {email}")

        return self.api_client.post("/users", {"name": name, "email": email})  # type: ignore[union-attr]


class FileProcessor:
    """File processing with real I/O side effects."""

    def process(self, path: Path) -> list[str]:
        lines = path.read_text().splitlines()

        return [line.strip() for line in lines if line.strip()]

    def count_words(self, path: Path) -> dict[str, int]:
        words: dict[str, int] = {}

        for line in self.process(path):
            for word in line.split():
                words[word] = words.get(word, 0) + 1

        return words


def fibonacci(n: int) -> int:
    """Recursive fibonacci — intentionally slow, useful for parametrize demos."""
    if n <= 1:
        return n

    return fibonacci(n - 1) + fibonacci(n - 2)


async def async_fetch(url: str, delay: float = 0.01) -> dict[str, object]:
    """Simulated async HTTP fetch with configurable latency."""

    await asyncio.sleep(delay)

    return {"url": url, "status": 200}
