"""Load clean shipments into the SQLite star schema."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from paper_imports import DB_PATH, SQL_DIR


def build(shipments: pd.DataFrame, path: Path = DB_PATH) -> None:
    """Rebuild the database from scratch, so running it again never adds rows twice."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)

    names = sorted(set(shipments["origin"]) | set(shipments["market"]))
    countries = {name: key for key, name in enumerate(names, start=1)}
    products = (
        shipments[["hs_code", "product_type", "category"]]
        .drop_duplicates()
        .sort_values("hs_code")
        .reset_index(drop=True)
    )
    products.insert(0, "product_key", products.index + 1)
    product_keys = products.set_index("hs_code")["product_key"]

    fact = pd.DataFrame(
        {
            "shipment_key": range(1, len(shipments) + 1),
            "product_key": shipments["hs_code"].map(product_keys),
            "origin_key": shipments["origin"].map(countries),
            "market_key": shipments["market"].map(countries),
            **{c: shipments[c] for c in ["quantity", "description", "shipper", "consignee"]},
        }
    )

    with closing(sqlite3.connect(path)) as con, con:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript((SQL_DIR / "schema.sql").read_text())
        con.executemany(
            "INSERT INTO dim_country (country, country_key) VALUES (?, ?)", countries.items()
        )
        products.to_sql("dim_product", con, if_exists="append", index=False)
        fact.to_sql("fact_shipment", con, if_exists="append", index=False)
