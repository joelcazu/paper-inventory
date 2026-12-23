import pandas as pd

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


def test_check_figures_in_the_powerbi_guide():
    """The guide tells the reader which numbers to expect; keep them true."""
    fact = pd.read_csv(COMMITTED / "fact_shipment.csv")
    for table, key in [("product", "product"), ("origin", "origin"), ("market", "market")]:
        fact = fact.merge(pd.read_csv(COMMITTED / f"dim_{table}.csv"), on=f"{key}_key")
    paper = fact[(fact.product_type == "Paper") & (fact.origin != "Unknown")]
    chile = paper[paper.market == "Chile"]
    printing = chile[chile.category == "Printing & writing paper"]
    guide = (ROOT / "powerbi" / "BUILD_GUIDE.md").read_text(encoding="utf-8")

    for label, rows in [
        ("Nothing selected", paper),
        ("Chile", chile),
        ("Canada", paper[paper.market == "Canada"]),
        ("Chile + Printing & writing paper", printing),
    ]:
        share = rows.origin.value_counts(normalize=True)
        hhi = ((share * 100) ** 2).sum()
        line = f"| {label} | {len(rows)} | {len(share)} | {share.max():.1%} | {hhi:,.0f} |"
        assert line in guide, f"expected in guide: {line}"
