import pandas as pd

df = pd.read_csv("books.csv")

dirty_df = df.head(20).copy()

# IMPORTANT: convert price to object BEFORE assigning text
dirty_df["price"] = dirty_df["price"].astype(object)

# Confirm the data type changed
print("Price dtype:", dirty_df["price"].dtype)

# Introduce intentional data-quality problems
dirty_df.loc[0, "title"] = "  A Light in the Attic  "
dirty_df.loc[1, "price"] = "£53.74"
dirty_df.loc[2, "price"] = "£50.10"
dirty_df.loc[3, "title"] = None
dirty_df.loc[4, "price"] = None
dirty_df.loc[5, "rating"] = " five "
dirty_df.loc[6, "availability"] = " In stock "

# Add a duplicate record
dirty_df = pd.concat(
    [dirty_df, dirty_df.iloc[[7]]],
    ignore_index=True
)

dirty_df.to_csv(
    "raw_books_messy.csv",
    index=False
)

print("Messy test dataset created!")
print(dirty_df.head(10))