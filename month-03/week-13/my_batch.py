"""Reproject every LGA points GeoPackage in a folder into a specified UTM coordinate reference system.
Run from the root of your repository:
    uv run month-03/week-13/my_batch.py
"""

import logging
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd

INPUT_FOLDER = Path("data/processed/lga_points")
OUTPUT_FOLDER = Path("data/processed/reprojected_lga_points")
SUMMARY_FILE = Path("month-03/week-13/my_batch_summary.csv")
LOG_FILE = Path("month-03/week-13/my_batch_run.log")
WORKING_CRS = "EPSG:32631"
OVERWRITE = False

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8"), 
        logging.StreamHandler()
    ],
    force=True
)
logging.info("Batch reprojection script started.")
logging.getLogger("pyogrio").setLevel(logging.WARNING)

def reproject_one(gpkg_path):
    points = gpd.read_file(gpkg_path)

    if points.crs is None:
        raise ValueError("Input dataset has no defined CRS")
    reprojected = points.to_crs(WORKING_CRS)
    return reprojected

def process_one(gpkg_path):
    out_path = OUTPUT_FOLDER / f"{gpkg_path.stem}.gpkg"
    if out_path.exists() and not OVERWRITE:
        logging.info(
            "Skipping %s, output already exists", 
            gpkg_path.name
        )

        return {
            "file": gpkg_path.name, 
            "status": "skipped", 
            "points": None
        }
    points = reproject_one(gpkg_path)
    points.to_file(
        out_path, 
        layer="reprojected", 
        driver="GPKG", 
        index=False
    )

    logging.info(
        "Reprojected %s: %d points",
        gpkg_path.name,
        len(points)
    )
    return {
        "file": gpkg_path.name,
        "status": "done",
        "points": len(points)
    }

def main():
    start = time.perf_counter()
    OUTPUT_FOLDER.mkdir(
        parents=True, 
        exist_ok=True
    )

    SUMMARY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not INPUT_FOLDER.exists():
        raise FileNotFoundError(
            f"Input folder does not exist: {INPUT_FOLDER}"
        )
    results = []
    gpkg_files = sorted(INPUT_FOLDER.glob("*.gpkg"))
    if not gpkg_files:
        logging.warning("No GeoPackage files found.")
        return
    logging.info(
        "Found %d GeoPackage files",
        len(gpkg_files)
    )
    for gpkg_path in gpkg_files:
        try:
            results.append(process_one(gpkg_path))
        except Exception as error:
            logging.error(
                "Failed on %s: %s",
                gpkg_path.name,
                error
            )
            results.append(
                {
                    "file": gpkg_path.name,
                    "status": "failed",
                    "points": None
                }
            )

    summary = pd.DataFrame(results)
    summary["points"] = summary["points"].astype("Int64")
    summary.to_csv(SUMMARY_FILE, index=False)
    elapsed = time.perf_counter() - start
    logging.info(
        "Finished %d files in %.1f seconds",
        len(results),
        elapsed
    )

    logging.info(
        "Completed: %d | Failed: %d | Skipped: %d",
        (summary["status"] == "done").sum(),
        (summary["status"] == "failed").sum(),
        (summary["status"] == "skipped").sum()
    )
    print(summary)

    if __name__ == "__main__":
        main()