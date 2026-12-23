"""Sourcing-concentration analysis of paper shipment records."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_WORKBOOK = ROOT / "data" / "raw" / "paper_inventory.xlsx"
DB_PATH = ROOT / "data" / "paper_imports.db"
SQL_DIR = ROOT / "sql"
