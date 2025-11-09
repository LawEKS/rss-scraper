from typing import Callable

import httpx
import pytest
import respx

import scraper


@pytest.fixture
def text_from_strings() -> Callable[list[str], str]:
    def _text_from_strings(strings: list[str]) -> str:
        return "\n".join(strings)

    return _text_from_strings


def test_can_fix_entires_from_text_with_broken_rss_urls(text_from_strings):
    lines = [
        "UK entertainment http://example.com/blogs-about-",
        "football",
    ]
    text = text_from_strings(lines)
    entries = scraper.extract_entries_from_text(text)
    entries = scraper.fix_broken_entries(entries)

    assert len(entries) == 1
    assert (
        entries[0].content == "UK entertainment http://example.com/blogs-about-football"
    )


@pytest.fixture
def sample_rss_feed():
    return scraper.RSSFeed(country="UK", category="news", url="https://example.com/rss")


@pytest.fixture
def sample_rss_content():
    return """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
    <title>Example RSS Feed</title>
    <description>Test RSS feed</description>
    <item>
        <title>Test Article 1</title>
        <description>Test description 1</description>
    </item>
    <item>
        <title>Test Article 2</title>
        <description>Test description 2</description>
    </item>
</channel>
</rss>"""


@respx.mock
@pytest.mark.asyncio
async def test_download_rss_content_success(sample_rss_feed, sample_rss_content):
    respx.get(sample_rss_feed.url).mock(
        return_value=httpx.Response(
            200,
            text=sample_rss_content,
            headers={"Content-Type": "application/rss+xml"},
        )
    )

    async with httpx.AsyncClient() as client:
        rss_content, metadata = await scraper.download_rss_content(
            client, sample_rss_feed
        )

    assert rss_content.url == sample_rss_feed.url
    assert rss_content.content == sample_rss_content
    assert metadata["content_type"] == "application/rss+xml"
    assert "failure_code" not in metadata
    assert "failure_type" not in metadata


@respx.mock
@pytest.mark.asyncio
async def test_download_rss_content_404_error(sample_rss_feed):
    respx.get(sample_rss_feed.url).mock(
        return_value=httpx.Response(404, text="Not Found")
    )

    async with httpx.AsyncClient() as client:
        rss_content, metadata = await scraper.download_rss_content(
            client, sample_rss_feed
        )

    assert rss_content.url == sample_rss_feed.url
    assert rss_content.content == ""
    assert metadata["failure_code"] == 404
    assert "content_type" not in metadata
    assert "failure_type" not in metadata


@respx.mock
@pytest.mark.asyncio
async def test_download_rss_content_timeout_error(sample_rss_feed):
    respx.get(sample_rss_feed.url).mock(
        side_effect=httpx.TimeoutException("Request timeout")
    )

    async with httpx.AsyncClient() as client:
        rss_content, metadata = await scraper.download_rss_content(
            client, sample_rss_feed
        )

    assert rss_content.url == sample_rss_feed.url
    assert rss_content.content == ""
    assert metadata["failure_type"] == "TimeoutException"
    assert "failure_code" not in metadata
    assert "content_type" not in metadata


@respx.mock
@pytest.mark.asyncio
async def test_download_rss_content_connection_error(sample_rss_feed):
    respx.get(sample_rss_feed.url).mock(
        side_effect=httpx.ConnectError("Connection failed")
    )

    async with httpx.AsyncClient() as client:
        rss_content, metadata = await scraper.download_rss_content(
            client, sample_rss_feed
        )

    assert rss_content.url == sample_rss_feed.url
    assert rss_content.content == ""
    assert metadata["failure_type"] == "ConnectError"
    assert "failure_code" not in metadata
    assert "content_type" not in metadata


@respx.mock
@pytest.mark.asyncio
async def test_download_rss_content_html_response(sample_rss_feed):
    html_content = "<html><body><h1>Not RSS</h1></body></html>"
    respx.get(sample_rss_feed.url).mock(
        return_value=httpx.Response(
            200, text=html_content, headers={"Content-Type": "text/html"}
        )
    )

    async with httpx.AsyncClient() as client:
        rss_content, metadata = await scraper.download_rss_content(
            client, sample_rss_feed
        )

    assert rss_content.url == sample_rss_feed.url
    assert rss_content.content == html_content
    assert metadata["content_type"] == "text/html"
    assert "failure_code" not in metadata
    assert "failure_type" not in metadata


def test_extract_titles_from_rss_content(sample_rss_content):
    titles = scraper.extract_titles(sample_rss_content)

    assert len(titles) == 2
    assert titles[0] == "Test Article 1"
    assert titles[1] == "Test Article 2"


def test_extract_titles_with_max_titles_limit(sample_rss_content):
    titles = scraper.extract_titles(sample_rss_content, max_titles=1)

    assert len(titles) == 1
    assert titles[0] == "Test Article 1"
