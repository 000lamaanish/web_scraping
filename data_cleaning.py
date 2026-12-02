from datetime import datetime
import pandas as pd

dates = pd.Series([
    "2026-12-03",
    "03/12/2026",
    "December 3, 2026",
    "invalid date",
    None
])

def parse_date(value):
    if pd.isna(value):
        return pd.NaT

    formats = [
        "%Y-%m-%d",  # 2026-12-03
        "%d/%m/%Y",  # 03/12/2026
        "%B %d, %Y"  # December 3, 2026
    ]

    for date_format in formats:
        try:
            return datetime.strptime(value.strip(), date_format)
        except ValueError:
            continue

    return pd.NaT

clean_dates = dates.apply(parse_date)

print(clean_dates)