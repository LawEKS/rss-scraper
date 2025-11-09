# Design

## User Experience

- A dashboard where a user can trigger a workflow
- See progress of workflow grouped by country
- Can increase parallelism of workflow per country
- See distribution of sentiment in real time
- Can go back to previous workflows and perform different analysis

## Data Model

### rss_feed

- id
- country
- category
- rss_url

### rss_content

- id
- rss_feed_id
- content
- created_at

### extraction

- id
- rss_feed_id
- type
- content
- created_at

## Events

- download initiated
- rss content downloaded
- titles extraction started

## Edge cases

1. What happens if downloading the RSS feed fails?

## Questions

1. Should the scraper read in the PDF file as part of the process or can the PDF be pre-processed into more a convenient format before scraping?
2. How should extraction results be stored and presented?
3. Should the scraper process all feeds automatically or allow selective feed processing?
4. Should users be able to save and revisit previous scraping sessions?
