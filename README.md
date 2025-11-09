# RSS Scraper

A scraper to extract data from RSS feeds.

## Prerequisites

Choose one of the following options:

- **Option 1 (Docker):** [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/)
- **Option 2 (UV):** [UV](https://docs.astral.sh/uv/) - Python package manager

## Installation & Running

### Option 1: Using Docker (Recommended)

The easiest way to run the project:

```bash
# Build and run the scraper
docker compose up --build

# Or run in detached mode
docker compose up --build -d

# View logs if running in detached mode
docker compose logs -f
```

The scraper will process `rss-urls-1.pdf` and generate `rss-titles.json` with the titles from the RSS feeds.

To run the scraper again:

```bash
docker compose up
```

To rebuild (e.g., after dependency changes):

```bash
docker compose up --build
```

### Option 2: Using UV

1. Install dependencies:

   ```bash
   uv sync
   ```

2. Run the scraper:

   ```bash
   uv run main.py
   ```

This will generate an `rss-titels.json` with the titles from the RSS feeds.
