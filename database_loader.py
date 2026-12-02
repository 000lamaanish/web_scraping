
import sqlite3
import pandas as pd
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def create_database():
    """Create the database and books table if they do not exist."""

    connection = sqlite3.connect("books.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            product_url TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            price REAL NOT NULL,
            rating TEXT,
            availability TEXT
        )
    """)

    connection.commit()
    connection.close()

    logging.info("Database and books table created successfully")


def load_csv_to_database():
    """Load cleaned CSV records into SQLite using UPSERT."""

    df = pd.read_csv("cleaned_books.csv")

    connection = sqlite3.connect("books.db")

    try:
        cursor = connection.cursor()

        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO books (
                    product_url,
                    title,
                    price,
                    rating,
                    availability
                )
                VALUES (?, ?, ?, ?, ?)

                ON CONFLICT(product_url) DO UPDATE SET
                    title = excluded.title,
                    price = excluded.price,
                    rating = excluded.rating,
                    availability = excluded.availability
            """, (
                row["product_url"],
                row["title"],
                row["price"],
                row["rating"],
                row["availability"]
            ))

        connection.commit()

        logging.info(
            "Successfully processed %d records",
            len(df)
        )

    except sqlite3.Error:
        connection.rollback()
        logging.exception("Database ingestion failed")
        raise

    finally:
        connection.close()


def verify_database():
    """Verify database record count and display sample records."""

    connection = sqlite3.connect("books.db")

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM books")
        count = cursor.fetchone()[0]

        logging.info("Total books in database: %d", count)

        cursor.execute("""
            SELECT title, price, rating
            FROM books
            LIMIT 5
        """)

        rows = cursor.fetchall()

        print("\nSample database records:")

        for row in rows:
            print(row)

    finally:
        connection.close()


if __name__ == "__main__":
    create_database()
    load_csv_to_database()
    verify_database()
