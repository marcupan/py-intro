"""HTML parsing utilities."""
from dataclasses import dataclass, field

from bs4 import BeautifulSoup


@dataclass
class PageData:
    title: str
    links: list[str]
    headings: list[str]
    paragraphs: list[str]


def parse_page(html: str, base_url: str = "") -> PageData:
    """
    Parse HTML and extract structured data.

    Args:
        html: Raw HTML string.
        base_url: Base URL used to distinguish absolute from relative links
                  (currently only absolute links starting with "http" are kept).

    Returns:
        PageData with title, links, headings, and first 5 non-empty paragraphs.
    """

    soup = BeautifulSoup(html, "html.parser")

    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else ""

    links = [
        a["href"]
        for a in soup.find_all("a", href=True)
        if a["href"].startswith("http")
    ]

    headings = [
        tag.get_text(strip=True)
        for tag in soup.find_all(["h1", "h2", "h3"])
    ]

    paragraphs = [
        p.get_text(strip=True)
        for p in soup.find_all("p")
        if p.get_text(strip=True)
    ][:5]

    return PageData(title, links, headings, paragraphs)


def extract_text_chunks(html: str, min_length: int = 50) -> list[str]:
    """
    Extract visible text chunks from HTML.

    Removes <script> and <style> tags, splits text by newlines,
    and filters out chunks shorter than min_length.

    Args:
        html: Raw HTML string.
        min_length: Minimum character length for a chunk to be included.

    Returns:
        List of non-empty visible text chunks.
    """

    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style"]):
        tag.decompose()

    text = soup.get_text()

    chunks = [
        chunk.strip()
        for chunk in text.splitlines()
        if len(chunk.strip()) >= min_length
    ]

    return chunks
