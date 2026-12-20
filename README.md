# Karachi Housing Finder

A data-driven housing analysis and recommendation application built with Python and Streamlit as part of the PSEB AI Bootcamp – Week 2 Portfolio Project.

## Project Overview

Karachi Housing Finder processes raw property listings, cleans inconsistent housing data, stores structured information in SQLite, and helps users identify homes matching their preferred bedrooms, area size, and budget.

The application also provides interactive visualizations to compare housing prices across neighbourhoods and bedroom categories.

## Features

- **Data Cleaning and ETL:** Removes duplicate listings, normalizes neighbourhood names, handles invalid prices and outliers, and preserves missing construction-year values.
- **SQLite Database:** Stores cleaned property listings and neighbourhood information.
- **SQL Analysis:** Uses INNER JOIN, LEFT JOIN, GROUP BY, and parameterized HAVING queries.
- **Similar Home Matcher:** Uses Min-Max scaling and Euclidean distance to identify the closest matching properties.
- **Interactive Dashboard:** Provides three visualizations:
  - Median property price by neighbourhood.
  - Median property price by number of bedrooms.
  - Property size (Sq Ft) versus price, categorized by neighbourhood.
- **Data Quality Report:** Generates a JSON report containing ETL quality information.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core development |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical calculations and similarity matching |
| SQLite | Database storage and SQL queries |
| Streamlit | Interactive web application |
| Matplotlib & Seaborn | Data visualization |
| Pytest | Automated testing |

## Project Structure

```text
04_takehome_karachi_housing/
│
├── data/
│   ├── raw/
│   │   ├── areas.csv
│   │   └── listings_raw.csv
│   │
│   └── cleaned/
│
├── tests/
│   └── test_housing.py
│
├── app.py
├── housing_service.py
├── README.md
└── .gitignore
```

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/Imsandesh1/karachi-housing-finder.git
cd karachi-housing-finder
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Application

```bash
python -m streamlit run app.py
```

The Streamlit application will open in your browser.

## Run Automated Tests

```bash
pytest -v tests/test_housing.py
```

## Data Processing

The ETL pipeline processes the original housing listings by:

1. Removing duplicate listing IDs.
2. Standardizing neighbourhood names and mapping them to area IDs.
3. Removing invalid prices.
4. Identifying and removing extreme price outliers using the IQR method.
5. Preserving listings with missing `year_built` values.
6. Saving cleaned data into an SQLite database.
7. Generating a data quality report.

The original raw CSV files are kept unchanged.

## Similar Home Matching

The application compares properties using three features:

- Number of bedrooms.
- Property size in square feet.
- Property price in PKR Crore.

These features are normalized using Min-Max scaling. Euclidean distance is then used to calculate similarity scores and return the closest matching properties.

## Dashboard Visualizations

The dashboard includes three charts:

1. **Median Price by Neighbourhood:** Compares typical property prices across Karachi neighbourhoods.
2. **Median Price by Bedrooms:** Shows how median prices vary with the number of bedrooms.
3. **Area vs Price:** Illustrates the relationship between property size and price, with different colours representing neighbourhoods.

Each chart includes a plain-English explanation to help users interpret the data.

## Project Status

Completed the core ETL pipeline, SQL analysis, similar-home matching functionality, and interactive Streamlit dashboard.

---

**Project:** Karachi Housing Finder  
**Repository:** https://github.com/Imsandesh1/karachi-housing-finder  
**Program:** PSEB AI Bootcamp – Week 2 Portfolio Project
