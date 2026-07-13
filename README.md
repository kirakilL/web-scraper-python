# Book Catalog Web Scraper

A Python web scraper that crawls a paginated product catalog and exports every
item to a clean CSV file — **title, price, star rating, availability, and product URL**.

Built to demonstrate the full real-world scraping workflow buyers ask for:
paginated crawling, structured extraction, data cleaning, and CSV export.

## Features
- Crawls every catalog page automatically (follows the "next" button)
- Cleans data as it goes (converts `£51.77` → `51.77`, `"Three"` → `3`)
- Polite rate-limiting so it doesn't hammer the server
- Command-line options for page limit and output file

## Usage
```bash
pip install requests beautifulsoup4
python scraper.py                 # scrape everything -> books.csv
python scraper.py --pages 3       # first 3 pages only
python scraper.py --out data.csv  # custom output file
```

## Example output (`books.csv`)
| title | price_gbp | rating | availability | url |
|-------|-----------|--------|--------------|-----|
| A Light in the Attic | 51.77 | 3 | In stock | https://... |

## Tech
Python · requests · BeautifulSoup

*Target site: [books.toscrape.com](https://books.toscrape.com) — a public sandbox built for scraping practice.*
