"""Read the raw workbook and turn it into one tidy, classified shipment table."""

import re

import pandas as pd

from paper_imports import RAW_WORKBOOK

COLUMNS = {
    "HS Code": "hs_code",
    "Product Description": "description",
    "Shipper Name": "shipper",
    "Consignee Name": "consignee",
    "Standard Qty": "quantity",
    "Country Of Origin": "origin",
    "Country of Destination": "market",
}

UNKNOWN = "Unknown"

# HS headings (first four digits) are the same in every country. Later digits may not be.
PAPER_CATEGORIES = {
    "4707": "Recovered paper",
    "4802": "Printing & writing paper",
    "4803": "Tissue & hygiene",
    "4818": "Tissue & hygiene",
    "4804": "Kraft & packaging paper",
    "4805": "Kraft & packaging paper",
    "4809": "Coated & specialty paper",
    "4810": "Coated & specialty paper",
    "4811": "Coated & specialty paper",
    "4813": "Cigarette paper",
    "4817": "Stationery",
    "4820": "Stationery",
    "4819": "Bags & boxes",
    "4821": "Labels & other articles",
    "4823": "Labels & other articles",
}
PAPER_CHAPTERS = {"47", "48"}  # pulp & recovered paper; paper & paperboard


def read_raw(path=RAW_WORKBOOK) -> pd.DataFrame:
    # Text, not number: HS codes such as 09042219 lose their leading zero otherwise.
    return pd.read_excel(path, sheet_name="Data Sheet", dtype={"HS Code": str})


def _hs_code_from_text(description: str) -> str | None:
    match = re.search(r"H\.?S\.?\s*CODE\s*:?\s*([\d.]+)", description, flags=re.IGNORECASE)
    return match.group(1).replace(".", "") if match else None


def classify(hs_code: str) -> tuple[str, str]:
    """Return (product_type, category) for an HS code."""
    if hs_code == UNKNOWN:
        return "Unclassified", "Unclassified"
    if hs_code[:2] not in PAPER_CHAPTERS:
        return "Not paper", "Not paper"
    return "Paper", PAPER_CATEGORIES.get(hs_code[:4], "Other paper")


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Return the clean shipments and a report of every change made."""
    missing = [column for column in COLUMNS if column not in raw.columns]
    if missing:
        raise ValueError(f"Missing columns in the source data: {', '.join(missing)}")

    report = {"raw_rows": len(raw)}
    df = raw[list(COLUMNS)].rename(columns=COLUMNS).drop_duplicates().reset_index(drop=True)
    report["exact_duplicates_removed"] = report["raw_rows"] - len(df)

    df["description"] = df["description"].str.split().str.join(" ")

    no_code = df["hs_code"].isna()
    df["hs_code"] = df["hs_code"].astype(object)
    df.loc[no_code, "hs_code"] = df.loc[no_code, "description"].map(_hs_code_from_text)
    report["hs_codes_recovered"] = int((no_code & df["hs_code"].notna()).sum())
    df["hs_code"] = df["hs_code"].fillna(UNKNOWN)

    report["missing_origins"] = int(df["origin"].isna().sum())
    df["origin"] = df["origin"].fillna(UNKNOWN)

    df[["product_type", "category"]] = [classify(code) for code in df["hs_code"]]

    # Same product, route and quantity but different wording: reported, not deleted.
    report["possible_duplicates_kept"] = int(
        df.duplicated(["hs_code", "origin", "market", "quantity"]).sum()
    )
    report["clean_rows"] = len(df)
    for label, key in [
        ("Paper", "paper_rows"),
        ("Not paper", "not_paper_rows"),
        ("Unclassified", "unclassified_rows"),
    ]:
        report[key] = int(df["product_type"].eq(label).sum())
    return df, report
