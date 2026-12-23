"""Run the named SQL questions in sql/analysis and export tables for Power BI."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from paper_imports import DB_PATH, ROOT, SQL_DIR

POWERBI_TABLES = {
    "fact_shipment": """
        SELECT shipment_key, product_key, origin_key, market_key, quantity, description
        FROM fact_shipment ORDER BY shipment_key""",
    "dim_product": "SELECT * FROM dim_product ORDER BY product_key",
    "dim_origin": """
        SELECT country_key AS origin_key, country AS origin FROM dim_country
        WHERE country_key IN (SELECT origin_key FROM fact_shipment) ORDER BY 1""",
    "dim_market": """
        SELECT country_key AS market_key, country AS market FROM dim_country
        WHERE country_key IN (SELECT market_key FROM fact_shipment) ORDER BY 1""",
}


def run_sql(sql: str, path: Path = DB_PATH) -> pd.DataFrame:
    with closing(sqlite3.connect(path)) as con:
        return pd.read_sql_query(sql, con)


def run_query(name: str, path: Path = DB_PATH) -> pd.DataFrame:
    return run_sql((SQL_DIR / "analysis" / f"{name}.sql").read_text(), path)


def export_for_powerbi(path: Path = DB_PATH, folder: Path = ROOT / "powerbi" / "data") -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, sql in POWERBI_TABLES.items():
        run_sql(sql, path).to_csv(folder / f"{name}.csv", index=False, lineterminator="\n")
