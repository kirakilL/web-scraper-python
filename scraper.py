"""
Book catalog web scraper
-------------------------
Scrapes an online book catalog and saves every product to a clean CSV file:
title, price, star rating, stock availability, and product URL.

Demonstrates the exact workflow most "web scraping" buyers ask for:
paginated crawling, structured extraction, data cleaning, and CSV export.

Target: https://books.toscrape.com  (a public sandbox site built for scraping practice)

Usage:
    python scraper.py                 # scrape all pages -> books.csv
    python scraper.py --pages 3       # scrape only the first 3 pages
    python scraper.py --out data.csv  # choose the output file name

Requirements:
    pip install requests beautifulsoup4
"""

import argparse
import csv
import sys
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/"
START_PAGE = "https://books.toscrape.com/catalogue/page-1.html"

# The site encodes the star rating as a CSS class word ("Three"); map it to a number.
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def get_soup(url, session):
    """Fetch a URL politely and return a parsed BeautifulSoup object."""
    response = session.get(url, timeout=20)
    response.raise_for_status()
    # The catalog uses UTF-8; set it explicitly so prices/symbols decode correctly.
    response.encoding = "utf-8"
    return BeautifulSoup(response.text, "html.parser")


def parse_book(article, page_url):
    """Extract one book's fields from a product <article> element."""
    title = article.h3.a["title"].strip()

    # Price looks like "£51.77" -> keep the number as a float.
    raw_price = article.select_one("p.price_color").get_text(strip=True)
    price = float(raw_price.replace("£", "").replace("Â", "").strip())

    # Rating is stored as the second word in the class list, e.g. class="star-rating Three".
    rating_word = article.select_one("p.star-rating")["class"][1]
    rating = RATING_WORDS.get(rating_word, 0)

    availability = article.select_one("p.instock.availability").get_text(strip=True)

    # Build an absolute URL to the product page from the relative link.
    relative_link = article.h3.a["href"]
    product_url = urljoin(page_url, relative_link)

    return {
        "title": title,
        "price_gbp": price,
        "rating": rating,
        "availability": availability,
        "url": product_url,
    }


def scrape(max_pages=None, delay=0.5):
    """Crawl the catalog page by page and return a list of book dicts."""
    session = requests.Session()
    session.headers.update({"User-Agent": "portfolio-scraper/1.0 (educational demo)"})

    books = []
    url = START_PAGE
    page_count = 0

    while url:
        page_count += 1
        print(f"Scraping page {page_count}: {url}")
        soup = get_soup(url, session)

        for article in soup.select("article.product_pod"):
            books.append(parse_book(article, url))

        if max_pages and page_count >= max_pages:
            break

        # Follow the "next" button if there is one; otherwise we're done.
        next_link = soup.select_one("li.next a")
        url = urljoin(url, next_link["href"]) if next_link else None

        time.sleep(delay)  # be polite; don't hammer the server

    return books


def save_csv(books, out_path):
    """Write the scraped rows to a UTF-8 CSV file."""
    if not books:
        print("No books scraped; nothing to write.")
        return

    fieldnames = ["title", "price_gbp", "rating", "availability", "url"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(books)

    print(f"Saved {len(books)} books to {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Scrape a book catalog into a CSV file.")
    parser.add_argument("--pages", type=int, default=None, help="Max pages to scrape (default: all).")
    parser.add_argument("--out", default="books.csv", help="Output CSV file name.")
    parser.add_argument("--delay", type=float, default=0.5, help="Seconds to wait between pages.")
    args = parser.parse_args()

    try:
        books = scrape(max_pages=args.pages, delay=args.delay)
    except requests.RequestException as exc:
        print(f"Network error while scraping: {exc}", file=sys.stderr)
        sys.exit(1)

    save_csv(books, args.out)


if __name__ == "__main__":
    main()
