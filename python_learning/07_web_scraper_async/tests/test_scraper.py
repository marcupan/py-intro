"""Complete tests for web scraper — parser and fetcher."""
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from web_scraper.fetcher import FetchResult, fetch_many, fetch_url
from web_scraper.parser import PageData, extract_text_chunks, parse_page

from conftest import MINIMAL_HTML, NO_TITLE_HTML, SAMPLE_HTML


# ---------------------------------------------------------------------------
# parse_page tests
# ---------------------------------------------------------------------------


def test_parse_page_title() -> None:
    data = parse_page(SAMPLE_HTML)
    assert data.title == "Test Page"


def test_parse_page_no_title_returns_empty_string() -> None:
    data = parse_page(NO_TITLE_HTML)
    assert data.title == ""


def test_parse_page_extracts_absolute_links() -> None:
    data = parse_page(SAMPLE_HTML)
    assert "https://example.com" in data.links
    assert "https://other.com/page" in data.links


def test_parse_page_skips_relative_links() -> None:
    data = parse_page(SAMPLE_HTML)
    # Relative href "/relative" should not appear in the links list
    assert "/relative" not in data.links


def test_parse_page_headings_order() -> None:
    data = parse_page(SAMPLE_HTML)
    assert data.headings[0] == "Main Heading"
    assert data.headings[1] == "Sub Heading"


def test_parse_page_paragraphs_max_five() -> None:
    # Build HTML with 7 paragraphs
    html = "<html><body>" + "".join(f"<p>Para {i}</p>" for i in range(7)) + "</body></html>"
    data = parse_page(html)
    assert len(data.paragraphs) <= 5


def test_parse_page_returns_page_data_instance() -> None:
    data = parse_page(SAMPLE_HTML)
    assert isinstance(data, PageData)


# ---------------------------------------------------------------------------
# extract_text_chunks tests
# ---------------------------------------------------------------------------


def test_extract_text_chunks_filters_short() -> None:
    chunks = extract_text_chunks(SAMPLE_HTML, min_length=50)
    for chunk in chunks:
        assert len(chunk) >= 50


def test_extract_text_chunks_removes_script_content() -> None:
    chunks = extract_text_chunks(SAMPLE_HTML, min_length=1)
    full_text = " ".join(chunks)
    assert "var x = 1" not in full_text


def test_extract_text_chunks_removes_style_content() -> None:
    chunks = extract_text_chunks(SAMPLE_HTML, min_length=1)
    full_text = " ".join(chunks)
    assert "color: red" not in full_text


# ---------------------------------------------------------------------------
# fetch_url tests (mocked session)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_fetch_url_success() -> None:
    """Mock a successful 200 response."""
    mock_response = AsyncMock()
    mock_response.status = 200
    mock_response.text = AsyncMock(return_value="<html>ok</html>")
    mock_response.__aenter__ = AsyncMock(return_value=mock_response)
    mock_response.__aexit__ = AsyncMock(return_value=False)

    mock_session = MagicMock()
    mock_session.get = MagicMock(return_value=mock_response)

    result = await fetch_url(mock_session, "https://example.com")
    assert result.status == 200
    assert result.content == "<html>ok</html>"
    assert result.error is None


@pytest.mark.asyncio
async def test_fetch_url_timeout_returns_error() -> None:
    """asyncio.TimeoutError should be caught and returned as error='timeout'."""
    import asyncio

    mock_session = MagicMock()
    mock_session.get = MagicMock(side_effect=asyncio.TimeoutError())

    result = await fetch_url(mock_session, "https://slow.example.com", timeout=0.001)
    assert result.error == "timeout"
    assert result.status == 0


@pytest.mark.asyncio
async def test_fetch_url_stores_url_in_result() -> None:
    mock_response = AsyncMock()
    mock_response.status = 404
    mock_response.text = AsyncMock(return_value="")
    mock_response.__aenter__ = AsyncMock(return_value=mock_response)
    mock_response.__aexit__ = AsyncMock(return_value=False)

    mock_session = MagicMock()
    mock_session.get = MagicMock(return_value=mock_response)

    url = "https://example.com/missing"
    result = await fetch_url(mock_session, url)
    assert result.url == url


# ---------------------------------------------------------------------------
# fetch_many tests (mocked)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_fetch_many_returns_all_results() -> None:
    """fetch_many should return one FetchResult per input URL."""
    urls = ["https://a.com", "https://b.com", "https://c.com"]

    # Patch fetch_url to return a dummy result without real HTTP
    async def fake_fetch(session: object, url: str, timeout: float = 10.0) -> FetchResult:
        return FetchResult(url=url, status=200, content="ok")

    with patch("web_scraper.fetcher.fetch_url", side_effect=fake_fetch):
        results = await fetch_many(urls, concurrency=2)

    assert len(results) == 3
    result_urls = {r.url for r in results}
    assert result_urls == set(urls)
