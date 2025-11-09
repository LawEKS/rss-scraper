# RSS Scraper

A scraper to extract data from RSS feeds.

## Prerequisites

- [UV](https://docs.astral.sh/uv/) - Python package manager

## Installation & Running

1. Install dependencies:

   ```bash
   uv sync
   ```

2. Run the scraper:

   ```bash
   uv run main.py
   ```

This will generate an `rss-titels.json` with the titles from the RSS feeds.
