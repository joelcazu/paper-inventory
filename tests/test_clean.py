import pandas as pd
import pytest

from paper_imports.clean import clean, read_raw


def raw(**overrides):
    row = {
        "HS Code": "48025610",
        "Product Description": "PAPER",
        "Shipper Name": "*****",
        "Consignee Name": "*****",
        "Standard Qty": 10.0,
        "Country Of Origin": "Brazil",
        "Country of Destination": "Chile",
    }
    return row | overrides


def test_leading_zero_of_hs_code_survives_reading_the_workbook():
    codes = read_raw()["HS Code"]
    assert "09042219" in set(codes)  # coriander powder; a numeric read gives 9042219


def test_exact_duplicates_are_removed_and_counted():
    result, report = clean(pd.DataFrame([raw(), raw(), raw(**{"Standard Qty": 11.0})]))
    assert len(result) == 2
    assert report["exact_duplicates_removed"] == 1


def test_missing_hs_code_is_recovered_from_description():
    text = "593 ROLLS\nH.S. CODE: 4823.90.8850\nFREIGHT PREPAID"
    result, report = clean(
        pd.DataFrame([raw(**{"HS Code": None, "Product Description": text})])
    )
    assert result.loc[0, "hs_code"] == "4823908850"
    assert report["hs_codes_recovered"] == 1


def test_missing_hs_code_without_a_clue_is_unclassified():
    result, _ = clean(pd.DataFrame([raw(**{"HS Code": None})]))
    assert result.loc[0, "hs_code"] == "Unknown"
    assert result.loc[0, "product_type"] == "Unclassified"


def test_missing_origin_becomes_unknown():
    result, report = clean(pd.DataFrame([raw(**{"Country Of Origin": None})]))
    assert result.loc[0, "origin"] == "Unknown"
    assert report["missing_origins"] == 1


@pytest.mark.parametrize(
    ("hs_code", "description", "product_type", "category"),
    [
        ("48025610", "PAPEL PARA IMPRESION", "Paper", "Printing & writing paper"),
        ("48192090", "PAPER BAG", "Paper", "Bags & boxes"),
        ("47071090", "WASTE PAPER", "Paper", "Recovered paper"),
        ("09042219", "CORIANDER POWDER PACKED IN 400 PAPER BA", "Not paper", "Not paper"),
        ("96081010", "BOLIGRAFOS|PAPER MATE", "Not paper", "Not paper"),
    ],
)
def test_products_are_classified_by_hs_code_not_keyword(
    hs_code, description, product_type, category
):
    result, _ = clean(
        pd.DataFrame([raw(**{"HS Code": hs_code, "Product Description": description})])
    )
    assert result.loc[0, "product_type"] == product_type
    assert result.loc[0, "category"] == category


def test_missing_column_gives_a_clear_error():
    with pytest.raises(ValueError, match="Standard Qty"):
        clean(pd.DataFrame([raw()]).drop(columns="Standard Qty"))


def test_real_workbook_reconciles():
    result, report = clean(read_raw())
    assert report["raw_rows"] == 100
    assert report["exact_duplicates_removed"] == 8
    assert len(result) == report["clean_rows"] == 92
    assert report["paper_rows"] + report["not_paper_rows"] + report["unclassified_rows"] == 92
    assert not result["category"].eq("Other paper").any()  # every paper heading is mapped
