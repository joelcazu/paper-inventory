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
