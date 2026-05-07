"""Test fixtures for web scraper."""
import pytest

SAMPLE_HTML = """
<!DOCTYPE html>
<html>
<head><title>Test Page</title></head>
<body>
    <h1>Main Heading</h1>
    <h2>Sub Heading</h2>
    <p>First paragraph with enough text to be useful for testing purposes.</p>
    <p>Second paragraph also has some meaningful content here to test extraction.</p>
    <p>Short</p>
    <a href="https://example.com">External Link</a>
    <a href="/relative">Relative Link</a>
    <a href="https://other.com/page">Another Link</a>
    <script>var x = 1;</script>
    <style>body { color: red; }</style>
</body>
</html>
"""

MINIMAL_HTML = "<html><body><p>Hello</p></body></html>"

NO_TITLE_HTML = "<html><body><h1>Just a heading</h1></body></html>"
