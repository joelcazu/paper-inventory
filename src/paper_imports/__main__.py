"""Rebuild everything: python -m paper_imports"""

from paper_imports import DB_PATH, SQL_DIR
from paper_imports.analysis import export_for_powerbi, run_query
from paper_imports.charts import save_charts
from paper_imports.clean import clean, read_raw
from paper_imports.database import build


def main() -> None:
    shipments, report = clean(read_raw())
    build(shipments, DB_PATH)
    export_for_powerbi()
    save_charts()

    print("DATA QUALITY")
    for key, value in report.items():
        print(f"  {key.replace('_', ' '):<28}{value:>5}")
    for query in sorted((SQL_DIR / "analysis").glob("*.sql")):
        print(f"\n{query.stem.replace('_', ' ').upper()}")
        print(run_query(query.stem).to_string(index=False))


if __name__ == "__main__":
    main()
