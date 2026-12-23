import sqlite3
from contextlib import closing

import pytest

from paper_imports.analysis import run_query
from paper_imports.clean import clean, read_raw
from paper_imports.database import build


@pytest.fixture(scope="module")
def shipments():
    return clean(read_raw())[0]


@pytest.fixture
def db(shipments, tmp_path):
    path = tmp_path / "test.db"
    build(shipments, path)
    return path


def scalar(path, sql):
    with closing(sqlite3.connect(path)) as con:
        return con.execute(sql).fetchone()[0]


def test_rebuilding_does_not_duplicate_rows(shipments, db):
    build(shipments, db)
    assert scalar(db, "SELECT COUNT(*) FROM fact_shipment") == len(shipments)


def test_every_shipment_joins_to_every_dimension(shipments, db):
    assert scalar(db, "SELECT COUNT(*) FROM v_shipment") == len(shipments)


def test_foreign_keys_are_intact(db):
    with closing(sqlite3.connect(db)) as con:
        assert con.execute("PRAGMA foreign_key_check").fetchall() == []


def test_concentration_matches_an_independent_pandas_calculation(shipments, db):
    paper = shipments[
        (shipments.product_type == "Paper")
        & (shipments.origin != "Unknown")
        & (shipments.market == "Chile")
    ]
    expected = ((paper.origin.value_counts(normalize=True) * 100) ** 2).sum()
    actual = run_query("concentration_by_market", db).set_index("market").loc["Chile", "hhi"]
    assert actual == pytest.approx(expected, abs=1)


def test_origin_shares_add_up_to_100_percent_per_market(db):
    totals = run_query("origin_share_by_market", db).groupby("market")["share_pct"].sum()
    assert totals.tolist() == pytest.approx([100] * len(totals), abs=0.5)


def test_markets_with_too_few_shipments_get_no_concentration_score(db):
    assert set(run_query("concentration_by_market", db).market) == {"Canada", "Chile"}
