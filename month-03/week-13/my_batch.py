"""
WorldPop CSV to Point GeoPackage
Converts WorldPop population data from CSV to point features.

Run from the root of your repository:
    uv run month-03/week-13/my_batch.py
"""

import time
import logging
from pathlib import Path

import pandas as pd
import geopandas as gpd


# ==============================
# SETTINGS
# ==============================

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[1]

INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "WorldPop_Population.csv"

OUTPUT_FOLDER = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = OUTPUT_FOLDER / "WorldPop_Points.gpkg"

SUMMARY_FILE = SCRIPT_DIR / "summary.csv"
LOG_FILE = SCRIPT_DIR / "run.log"

CRS = "EPSG:4326"


# ==============================
# LOGGING
# ==============================

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)


# ==============================
# PROCESSING FUNCTION
# ==============================

def convert_csv_to_points():

    logging.info("WorldPop CSV to point conversion started.")

    # Read input CSV
    df = pd.read_csv(INPUT_FILE)

    logging.info(f"Input records: {len(df)}")

    # Check required columns
    required_columns = ["Population", "X", "Y"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    # Convert coordinate and population columns to numeric
    for column in required_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Remove records with missing coordinates
    df = df.dropna(subset=["X", "Y"])

    # Create point geometries
    gdf = gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df["X"], df["Y"]),
        crs=CRS
    )

    # Create output folder
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    # Save GeoPackage
    gdf.to_file(OUTPUT_FILE, driver="GPKG")

    logging.info(f"Points created: {len(gdf)}")
    logging.info(f"GeoPackage saved: {OUTPUT_FILE}")

    # Create summary
    summary = pd.DataFrame({
        "Input File": [INPUT_FILE.name],
        "Total Points Created": [len(gdf)],
        "CRS": [CRS],
        "Output File": [OUTPUT_FILE.name]
    })

    summary.to_csv(SUMMARY_FILE, index=False)

    logging.info("Summary CSV created.")
    logging.info("WorldPop conversion completed successfully.")

    return len(gdf)


# ==============================
# MAIN FUNCTION
# ==============================

def main():

    start_time = time.perf_counter()

    try:
        total_points = convert_csv_to_points()

        end_time = time.perf_counter()
        duration = end_time - start_time

        logging.info(f"Processing time: {duration:.2f} seconds")

        print("Conversion completed successfully!")
        print(f"Total points created: {total_points}")
        print(f"Processing time: {duration:.2f} seconds")

    except Exception as e:
        logging.exception("An error occurred during processing.")
        print(f"Error: {e}")


if __name__ == "__main__":
    main()