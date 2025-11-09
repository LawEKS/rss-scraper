import json
import asyncio
import time
from collections import defaultdict
from dataclasses import dataclass, field
from xml.etree.ElementTree import XML, ParseError

import feedparser
import httpx
from logger import get_logger

logger = get_logger(__name__)


def async_timing_decorator(func):
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        logger.debug(f"{func.__name__} took {execution_time:.4f} seconds to execute")
        return result

    return wrapper


@dataclass
class Entry:
    line_number: int
    content: str
    parts: tuple[str, ...] = field(init=False)

    @property
    def is_valid(self) -> bool:
        return len(self.parts) == 3

    def __post_init__(self):
        self.parts = tuple(self.content.split(" ", 2))


def extract_entries_from_text(text: str) -> list[Entry]:
    entries = []

    line_number = 0
    for line in text.splitlines():
        if "country category rss-url" in line or "RSS URLs" in line:
            continue
        entries.append(Entry(line_number=line_number, content=line))
        line_number += 1

    return entries


def fix_broken_entries(entries: list[Entry]) -> list[Entry]:
    if not entries:
        return []

    fixed_entries = [entries[0]]
    for i in range(1, len(entries)):
        current_entry = entries[i]
        previous_entry = fixed_entries[-1]

        if not current_entry.is_valid:
            merged_content = previous_entry.content + current_entry.content
            merged_entry = Entry(
                line_number=previous_entry.line_number, content=merged_content
            )

            if merged_entry.is_valid:
                fixed_entries[-1] = merged_entry
        else:
            fixed_entries.append(current_entry)

    return fixed_entries


@dataclass
class RSSFeed:
    country: str
    category: str
    url: str

    @classmethod
    def from_entry(cls, entry: Entry) -> "RSSFeed":
        country, category, url = entry.parts
        return cls(country=country, category=category, url=url)


def extract_rss_feeds_from_entries(entries: list[Entry]) -> list[RSSFeed]:
    rss_feeds = [RSSFeed.from_entry(entry) for entry in entries]
    return rss_feeds


@dataclass
class RSSContent:
    url: str
    content: str


async def download_rss_content(
    http_client: httpx.AsyncClient, rss_feed: RSSFeed
) -> tuple[RSSContent, dict]:
    rss_content = RSSContent(url=rss_feed.url, content="")
    metadata = {}
    try:
        response = await http_client.get(rss_feed.url)
        response.raise_for_status()
        if response.status_code == 200:
            content_type = response.headers.get("Content-Type", "")
            metadata["content_type"] = content_type
            rss_content.content = response.text
    except httpx.HTTPStatusError as exc:
        metadata["failure_code"] = exc.response.status_code
    except httpx.HTTPError as exc:
        metadata["failure_type"] = type(exc).__name__
    except Exception as exc:
        metadata["failure_type"] = type(exc).__name__
    return rss_content, metadata


def collect_download_metadata(results: list[tuple[str, dict]]) -> None:
    failure_codes = defaultdict(int)
    failure_types = defaultdict(int)
    content_types = defaultdict(int)

    for i, result in enumerate(results):
        _, metadata = result
        if "content_type" in metadata:
            content_types[metadata["content_type"]] += 1
        if "failure_code" in metadata:
            failure_codes[metadata["failure_code"]] += 1
        if "failure_type" in metadata:
            failure_types[metadata["failure_type"]] += 1

    total_downloads = len(results)
    total_failure_codes = sum(failure_codes.values())
    total_failure_types = sum(failure_types.values())
    total_failures = total_failure_codes + total_failure_types
    successful_downloads = total_downloads - total_failures
    total_content_types = sum(content_types.values())
    total_rss_like_content_types = sum(
        [
            count
            for content_type, count in content_types.items()
            if "xml" in content_type.lower()
        ]
    )

    logger.debug("Download metadata summary:")
    logger.debug(f"Total downloads: {total_downloads}")
    logger.debug(f"Successful downloads: {successful_downloads}")
    logger.debug(f"Failed downloads: {total_failures}")

    logger.debug("Download failures summary:")
    logger.debug(f"Total failure codes: {total_failure_codes}")
    logger.debug(f"Total failure types: {total_failure_types}")

    logger.debug("Download failure summary details:")
    logger.debug("Download failures by code:")
    for code, count in failure_codes.items():
        logger.debug(f"  {code}: {count}")

    logger.debug("Download failures by type:")
    for failure_type, count in failure_types.items():
        logger.debug(f"  {failure_type}: {count}")

    logger.debug("Download content types summary:")
    logger.debug(f"Total content types: {total_content_types}")
    logger.debug(f"Total RSS-like content types: {total_rss_like_content_types}")
    logger.debug("Download content types:")
    for content_type, count in content_types.items():
        logger.debug(f"  {content_type}: {count}")


@async_timing_decorator
async def download_rss_content_from_rss_feeds(
    http_client: httpx.AsyncClient, rss_feeds: list[RSSFeed]
) -> list[str]:
    tasks = [download_rss_content(http_client, rss_feed) for rss_feed in rss_feeds]
    # TODO: Try out semaphore to limit concurrency to manage resource usage
    results = await asyncio.gather(*tasks)
    collect_download_metadata(results)
    return [rss_content for rss_content, _ in results]


def is_site_content_xml(content: str) -> bool:
    try:
        return XML(content) is not None
    except ParseError:
        return False


def filter_valid_rss_content(rss_contents: list[RSSContent]) -> list[RSSContent]:
    return [
        rss_content
        for rss_content in rss_contents
        if is_site_content_xml(rss_content.content)
    ]


def extract_titles(content: str, max_titles: int = 5) -> list[str]:
    feed = feedparser.parse(content)
    return [entry.title for entry in feed.entries[:max_titles]]


@dataclass
class RSSTitles:
    url: str
    titles: list[str]

    @classmethod
    def from_rss_content(
        cls, rss_content: RSSContent, max_titles: int = 5
    ) -> "RSSTitles":
        titles = extract_titles(rss_content.content, max_titles)
        return cls(url=rss_content.url, titles=titles)


def extract_rss_titles_from_contents(rss_contents: list[RSSContent]) -> list[RSSTitles]:
    return [RSSTitles.from_rss_content(rss_content) for rss_content in rss_contents]


def save_rss_titles(rss_titles: list[RSSTitles], filepath: str) -> None:
    data = {
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "rss_titles": [rss_title.__dict__ for rss_title in rss_titles],
    }
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False))
