
import csv
import logging
import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from urllib.parse import urljoin
import json

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("scraper.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# Create a reusable HTTP session
session = requests.Session()

# Configure retry behavior
retry_strategy = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[
        429, 500, 502, 503, 504
    ],
    allowed_methods=["GET"],
    respect_retry_after_header=True
)

# Attach retry strategy to the session
adapter = HTTPAdapter(
    max_retries=retry_strategy
)

session.mount("https://", adapter)
session.mount("http://", adapter)

# Add User-Agent header
session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 "
        "(compatible; DatheonInternScraper/1.0)"
    )
})


def fetch_page(url):
    try:
        response = session.get(
            url,
            timeout=10
        )

        response.raise_for_status()

        logging.info(
            "Successfully fetched: %s",
            url
        )

        return response.content

    except requests.exceptions.RequestException as e:
        logging.error(
            "Request failed for %s: %s",
            url,
            e
        )

        return None


def extract_books(html, page_url):
    soup = BeautifulSoup(html, "html.parser")

    book_containers = soup.find_all(
        "article",
        class_="product_pod"
    )

    books = []

    for book in book_containers:
        title_element = book.find("h3").find("a")

        # Extract complete title
        title = title_element.get("title")

        if not title:
            title = title_element.get_text(strip=True)

        # Extract price
        price = book.find(
            "p",
            class_="price_color"
        ).get_text(strip=True)

        # Extract rating
        rating_element = book.find(
            "p",
            class_="star-rating"
        )

        rating = (
            rating_element.get("class")[-1]
            if rating_element
            else "Unknown"
        )

        # Extract availability
        availability_element = book.find(
            "p",
            class_="availability"
        )

        availability = (
            availability_element.get_text(
                " ",
                strip=True
            )
            if availability_element
            else "Unknown"
        )

        # Extract product URL
        relative_url = title_element.get("href")

        product_url = urljoin(
            page_url,
            relative_url
        )

        book_data = {
            "title": title,
            "price": price,
            "rating": rating,
            "availability": availability,
            "product_url": product_url
        }

        books.append(book_data)

    logging.info(
        "Extracted %d books",
        len(books)
    )

    return books


def transform_book(book):
    title = book["title"].strip()
    price = book["price"].replace("£", "").strip()

    if not title:
        logging.warning("Skipping book with empty title")
        return None

    try:
        numeric_price = float(price)

    except ValueError:
        logging.warning("Invalid price for book: %s", title)
        return None

    if numeric_price <= 0:
        logging.warning("Non-positive price for book: %s", title)
        return None


    return {
        "title": title,
        "price": numeric_price,
        "rating": book["rating"],
        "availability": book["availability"],
        "product_url": book["product_url"]
    }


def remove_duplicates(books):
    unique_books = {}
    for book in books:
        unique_books[book["product_url"]] = book

    cleaned_books = list(unique_books.values())

    removed = len(books) - len(cleaned_books)
    logging.info("Removed %s duplicate records", removed)

    return cleaned_books

def validate_books(books):
    invalid_books = []

    for book in books:
        if not book["title"]:
            invalid_books.append(book)
        elif not isinstance(book["price"], (int, float)):
            invalid_books.append(book)
        elif book["price"] <= 0:
            invalid_books.append(book)

    logging.info("Total records: %s", len(books))
    logging.info("Invalid records: %s", len(invalid_books))

    if invalid_books:
        logging.warning("Data quality check failed!")
    else:
        logging.info("Data quality check passed!")

    return invalid_books

def scrape_all_pages():
    all_books = []
    page = 1

    while True:
        if page == 1:
            url = "https://books.toscrape.com/"
        else:
            url = (
                "https://books.toscrape.com/"
                f"catalogue/page-{page}.html"
            )

        logging.info("Starting page %d", page)

        html = fetch_page(url)

        if html is None:
            logging.info("Stopping pagination at page %d", page)
            break

        extracted_books = extract_books(
            html,
            url
        )

        if not extracted_books:
            logging.info("No books found on page %d", page)
            break

        for book in extracted_books:
            cleaned_book = transform_book(book)

            if cleaned_book is not None:
                all_books.append(cleaned_book)

        logging.info(
            "Completed page %d. Total collected: %d",
            page,
            len(all_books)
        )

        page += 1

    return all_books


def save_to_csv(books):
    if not books:
        logging.warning("No books available to save")
        return

    with open("books.csv", "w", newline="", encoding="utf-8") as file:
        fieldnames = [
            "title",
            "price",
            "rating",
            "availability",
            "product_url"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(books)

    logging.info("Successfully saved %d books to books.csv", len(books))


def save_to_json(books):
    if not books:
        logging.warning("No books available to save")
        return

    with open(
        "books.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            books,
            file,
            indent=4,
            ensure_ascii=False
        )

    logging.info(
        "Successfully saved %d books to books.json",
        len(books)
    )

def main():
    logging.info("Scraper pipeline started")

    books = scrape_all_pages()
    books = remove_duplicates(books)
    invalid_books = validate_books(books)

    if invalid_books:
       logging.error("Invalid records found. Pipeline stopped.")
       return

    save_to_csv(books)
    save_to_json(books)

    logging.info(
        "Scraper pipeline finished. Total books: %d",
        len(books)
    )


if __name__ == "__main__":
    main()


