"""
Take-Home Exercise Starter: Pure Pandas + NumPy + SQLite service
================================================================
Fill in each `# TODO` below using the hints, then verify with:
  pytest -v week2/day2/04_takehome_karachi_housing/tests/test_housing.py
"""

import json
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd

# Use this mapping in Task 1 to standardize messy raw neighborhood strings
AREA_MAP = {
    "dha phase 6": "DHA Phase 6",
    "dha-6": "DHA Phase 6",
    "clifton": "Clifton",
    "pechs": "PECHS",
    "gulshan-e-iqbal": "Gulshan-e-Iqbal",
    "gulshan": "Gulshan-e-Iqbal",
    "north nazimabad": "North Nazimabad",
    "bahria town": "Bahria Town",
}

MATCH_FEATURE_COLS = ["bedrooms", "sqft", "price_crore"]



def run_housing_etl(
    areas_df: pd.DataFrame,
    raw_listings_df: pd.DataFrame,
    db_path: Path,
) -> tuple[pd.DataFrame, dict]:

    # 1. Copy the raw data
    clean = raw_listings_df.copy()
    areas = areas_df.copy()

    report = {
        "raw_listings": int(len(clean))
    }

    # 2. Remove duplicate listing IDs
    before = len(clean)
    clean = clean.drop_duplicates(subset=["listing_id"], keep="first")
    report["duplicates_removed"] = int(before - len(clean))

    # 3. Normalize neighborhood names
    clean["area_name"] = (
        clean["area_raw"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(AREA_MAP)
    )

    # Attach area IDs
    area_lookup = dict(zip(areas["area_name"], areas["area_id"]))
    clean["area_id"] = clean["area_name"].map(area_lookup)

    # 4. Remove zero and negative prices
    before = len(clean)
    clean = clean[clean["price_crore"] > 0].copy()
    report["negative_prices_dropped"] = int(before - len(clean))

    # 5. Remove price outliers using IQR
    q1 = clean["price_crore"].quantile(0.25)
    q3 = clean["price_crore"].quantile(0.75)
    iqr = q3 - q1
    upper_limit = q3 + 1.5 * iqr

    before = len(clean)
    clean = clean[clean["price_crore"] <= upper_limit].copy()
    report["outlier_prices_dropped"] = int(before - len(clean))

    # 6. Keep rows with missing year_built
    report["missing_year_built_kept"] = int(clean["year_built"].isna().sum())

    # Keep only the required columns
    columns = [
        "listing_id",
        "title",
        "area_id",
        "area_name",
        "bedrooms",
        "baths",
        "sqft",
        "price_crore",
        "year_built",
    ]

    clean = clean[columns].copy()
    report["clean_listings"] = int(len(clean))

    # 7. Create the output directory
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # 8. Save data into SQLite
    with sqlite3.connect(db_path) as conn:
        areas.to_sql("areas", conn, if_exists="replace", index=False)
        clean.to_sql("listings", conn, if_exists="replace", index=False)

    # 9. Save the quality report
    report_path = db_path.parent / "quality_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return clean, report



def query_all_listings(db_path: Path) -> pd.DataFrame:
    sql = """
        SELECT
            l.listing_id,
            l.title,
            a.area_name,
            a.zone,
            l.bedrooms,
            l.baths,
            l.sqft,
            l.price_crore,
            l.year_built
        FROM listings AS l
        INNER JOIN areas AS a
            ON l.area_id = a.area_id
        ORDER BY l.listing_id ASC
    """

    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)



def query_area_summary(db_path: Path, min_listings: int = 1) -> pd.DataFrame:
    sql = """
        SELECT
            a.area_name,
            a.zone,
            COUNT(l.listing_id) AS listing_count,
            ROUND(AVG(l.price_crore), 2) AS avg_price_crore,
            ROUND(MIN(l.price_crore), 2) AS min_price_crore,
            ROUND(MAX(l.price_crore), 2) AS max_price_crore
        FROM areas AS a
        INNER JOIN listings AS l
            ON a.area_id = l.area_id
        GROUP BY a.area_id, a.area_name, a.zone
        HAVING COUNT(l.listing_id) >= ?
        ORDER BY a.area_name ASC
    """

    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=(min_listings,))




def query_empty_areas(db_path: Path) -> pd.DataFrame:
    sql = """
        SELECT
            a.area_id,
            a.area_name,
            a.zone
        FROM areas AS a
        LEFT JOIN listings AS l
            ON a.area_id = l.area_id
        WHERE l.listing_id IS NULL
        ORDER BY a.area_name ASC
    """

    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)





def find_similar_homes(
    clean_df: pd.DataFrame,
    target_bedrooms: int,
    target_sqft: float,
    target_price_crore: float,
    top_n: int = 5,
) -> pd.DataFrame:

    features = ["bedrooms", "sqft", "price_crore"]

    df = clean_df.copy()

    # Create target home using the same feature order
    target_values = np.array([
        target_bedrooms,
        target_sqft,
        target_price_crore
    ], dtype=float)

    # Convert listing features to numeric values
    df[features] = df[features].apply(pd.to_numeric)

    # Min-Max scaling
    minimum = df[features].min().to_numpy(dtype=float)
    maximum = df[features].max().to_numpy(dtype=float)

    feature_range = maximum - minimum
    feature_range[feature_range == 0] = 1

    scaled_listings = (
        df[features].to_numpy(dtype=float) - minimum
    ) / feature_range

    scaled_target = (target_values - minimum) / feature_range

    # Euclidean distance
    distances = np.linalg.norm(
        scaled_listings - scaled_target,
        axis=1
    )

    # Convert distance into match percentage
    max_distance = np.sqrt(len(features))

    match_percentages = (
        1 - distances / max_distance
    ) * 100

    df["match_pct"] = np.clip(match_percentages, 0, 100)

    # Sort by highest match percentage
    df = df.sort_values(
        by="match_pct",
        ascending=False
    )

    return df.head(top_n).reset_index(drop=True)
