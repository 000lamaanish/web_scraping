import pandas as pd
import logging
import json

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def load_data(filepath):
    df = pd.read_csv(filepath)

    logging.info("Loaded %d records", len(df))

    return df


def clean_text(df):
    text_columns = [
        "title",
        "rating",
        "availability",
        "product_url"
    ]

    for column in text_columns:
        df[column] = df[column].str.strip()

    logging.info("Text fields cleaned")

    return df

def clean_price(df):
    # Convert price values to strings
    df["price"] = df["price"].astype("string")

    # Remove currency symbol and spaces
    df["price"] = (
        df["price"]
        .str.replace("£", "", regex=False)
        .str.strip()
    )

    # Convert prices to numeric
    # Invalid values become NaN
    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    logging.info("Price column normalized")

    return df

def clean_missing_and_categories(df):
    # Drop records missing essential fields
    before = len(df)

    df = df.dropna(
        subset=["title", "price", "product_url"]
    )

    removed = before - len(df)

    logging.info(
        "Removed %d records missing essential fields",
        removed
    )

    # Fill missing optional fields
    df["rating"] = df["rating"].fillna("Unknown")
    df["availability"] = df["availability"].fillna("Unknown")

    # Standardize rating text
    df["rating"] = df["rating"].str.strip().str.title()

    # Standardize availability text
    df["availability"] = (
        df["availability"]
        .str.strip()
        .str.lower()
        .replace({
            "in stock": "In stock",
            "out of stock": "Out of stock"
        })
    )

    logging.info("Missing values and categories handled")

    return df

def remove_duplicates(df):
    before = len(df)

    df = df.drop_duplicates(
        subset=["product_url"],
        keep="first"
    )

    removed = before - len(df)

    logging.info(
        "Removed %d duplicate records",
        removed
    )
    df = df.reset_index(drop=True)
    return df

def validate_schema(df):
    expected_columns = [
        "title",
        "price",
        "rating",
        "availability",
        "product_url"
    ]

    # Check that all required columns exist
    missing_columns = [
        column for column in expected_columns
        if column not in df.columns
    ]

    if missing_columns:
        logging.error(
            "Missing required columns: %s",
            missing_columns
        )
        return False

    # Check that price is numeric
    if not pd.api.types.is_numeric_dtype(df["price"]):
        logging.error("Price column is not numeric")
        return False

    # Check essential fields are not empty
    if df["title"].isna().any():
        logging.error("Title contains missing values")
        return False

    if df["price"].isna().any() or (df["price"] <= 0).any():
        logging.error("Price contains invalid values")
        return False

    if df["product_url"].isna().any():
        logging.error("Product URL contains missing values")
        return False

    logging.info("Schema validation passed")
    return True

def generate_quality_report(original_count, df):
    report = {
        "original_records": original_count,
        "cleaned_records": len(df),
        "records_removed": original_count - len(df),
        "missing_values": df.isna().sum().to_dict(),
        "duplicate_product_urls": int(
            df["product_url"].duplicated().sum()
        ),
        "schema_valid": True
    }

    with open("quality_report.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    logging.info("Quality report saved to quality_report.json")

def main():
    df = load_data("raw_books_messy.csv")
    original_count = len(df)

    df = clean_text(df)
    df = clean_price(df)
    df = clean_missing_and_categories(df)
    df = remove_duplicates(df)

    if not validate_schema(df):
        logging.error("Data validation failed. Stopping pipeline.")
        return

    df.to_csv("cleaned_books.csv", index=False)
    logging.info("Cleaned data saved to cleaned_books.csv")
    generate_quality_report(original_count, df)

    print(df.head(10))
    print("\nFinal record count:", len(df))

if __name__ == "__main__":
    main()
