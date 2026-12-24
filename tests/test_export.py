import csv
import re

from paper_imports import ROOT
from paper_imports.analysis import POWERBI_TABLES, export_for_powerbi
from paper_imports.clean import clean, read_raw
from paper_imports.database import build

COMMITTED = ROOT / "powerbi" / "data"


def test_committed_powerbi_files_match_the_pipeline(tmp_path):
    build(clean(read_raw())[0], tmp_path / "test.db")
    export_for_powerbi(tmp_path / "test.db", tmp_path)
    for name in POWERBI_TABLES:
        assert (tmp_path / f"{name}.csv").read_text(encoding="utf-8") == (
            COMMITTED / f"{name}.csv"
        ).read_text(encoding="utf-8"), f"{name}.csv is stale: run python -m paper_imports"


def test_data_embedded_in_the_powerbi_report_matches_the_pipeline():
    model = ROOT / "powerbi" / "paper_sourcing.SemanticModel" / "definition" / "tables"
    for name in POWERBI_TABLES:
        tmdl = (model / f"{name}.tmdl").read_text(encoding="utf-8")
        columns = re.search(r"type table \[(.+?)\]", tmdl).group(1).split(", ")
        columns = [column.split(" = ")[0] for column in columns]
        embedded = [
            [value.strip('"') for value in row.split(", ")]
            for row in re.findall(r"^\s*\{(.+)\},?$", tmdl, flags=re.MULTILINE)
        ]
        with open(COMMITTED / f"{name}.csv", encoding="utf-8", newline="") as file:
            expected = [[row[column] for column in columns] for row in csv.DictReader(file)]
        assert embedded == expected, f"{name} in the Power BI report is stale"
