import pandas as pd

# Load the raw CSV file
df = pd.read_csv("books.csv")

# Display first 5 rows
print("\n--- First 5 Rows ---")
print(df.head())

# Display dataset information
print("\n--- Dataset Information ---")
df.info()

# Check missing values
print("\n--- Missing Values ---")
print(df.isnull().sum())

# Check duplicate rows
print("\n--- Duplicate Rows ---")
print(df.duplicated().sum())

# Check data types
print("\n--- Data Types ---")
print(df.dtypes)

# Basic statistics
print("\n--- Price Statistics ---")
print(df["price"].describe())