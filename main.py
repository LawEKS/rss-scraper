import asyncio

import httpx
from pypdf import PdfReader

import scraper
from logger import get_logger

logger = get_logger(__name__)


def extract_pdf_text(path: str) -> str:
    reader = PdfReader(path)
    full_text = ""

    for page in reader.pages:
        full_text += page.extract_text() + "\n"

    return full_text


async def main():
    path = "rss-urls-1.pdf"
    text = extract_pdf_text(path)
    entries = scraper.extract_entries_from_text(text)
    logger.info(f"Extracted entries from text, {len(entries)=}")

    # TODO: Group by country - timeout might need to increase base on geography
    entries = scraper.fix_broken_entries(entries)
    logger.info(f"Fixed entries, {len(entries)=}")

    rss_feeds = scraper.extract_rss_feeds_from_entries(entries)
    logger.info(f"Extracted RSS feeds from entries, {len(rss_feeds)=}")

    rss_contents = []
    async with httpx.AsyncClient(follow_redirects=True, timeout=30) as client:
        rss_contents = await scraper.download_rss_content_from_rss_feeds(
            client, rss_feeds
        )
        logger.info(f"Downloaded RSS content from feeds, {len(rss_contents)=}")

    rss_contents = scraper.filter_valid_rss_content(rss_contents)
    logger.info(f"Filtered valid RSS content, {len(rss_contents)=}")

    rss_titles = scraper.extract_rss_titles_from_contents(rss_contents)
    logger.info(f"Extracted titles from RSS contents, {len(rss_titles)=}")

    results_path = "rss-titles.json"
    scraper.save_rss_titles(rss_titles, results_path)
    logger.info("Saved RSS titles to rss-titles.json")


if __name__ == "__main__":
    asyncio.run(main())
