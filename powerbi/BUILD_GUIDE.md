# Build the Power BI report

You need Power BI Desktop (free, Windows). The CSV files in `data/` are already
cleaned and shaped as a star schema.

## 1. Load the data

1. **Home > Get data > Text/CSV** and open `data/fact_shipment.csv`. Set **File origin** to
   *65001: Unicode (UTF-8)* and select **Load**.
2. Do the same for `dim_origin.csv`, `dim_market.csv` and `dim_product.csv`.
3. Select **Home > Transform data**, open `dim_product`, click the type icon on `hs_code`,
   choose **Text**, then **Replace current**. Without this, codes such as `09042219` lose
   their leading zero.
4. Select **Close & Apply**.

## 2. Check the model

In **Model view** you should see three one-to-many relationships, each with a **Single**
cross-filter direction. Drag the fields together if any are missing.

| From (one) | To (many) |
|---|---|
| `dim_product[product_key]` | `fact_shipment[product_key]` |
| `dim_origin[origin_key]` | `fact_shipment[origin_key]` |
| `dim_market[market_key]` | `fact_shipment[market_key]` |

Hide the `_key` columns and `quantity`. Quantities mix units (pieces, tonnes, sheets),
so adding them up gives a meaningless number.

## 3. Add the measures and theme

1. Create each measure in [`measures.dax`](measures.dax), in order, and set the formats
   noted in the comments.
2. **View > Themes > Browse for themes** and choose [`theme.json`](theme.json).

## 4. Build the page

```
Paper Sourcing Risk            [Market] [Category]
┌───────────┬────────────┬───────────┬───────────────┐
│ Shipments │ Top origin │ Its share │ HHI + band    │
├───────────┴────────────┼───────────┴───────────────┤
│ Shipments by origin    │ Origin x category matrix  │
├────────────────────────┴───────────────────────────┤
│ Category dependency table                          │
└────────────────────────────────────────────────────┘
```

| Visual | Fields |
|---|---|
| Two slicers (dropdown) | `dim_market[market]`; `dim_product[category]` |
| Cards | `Sourced Shipments`, `Top Origin`, `Top Origin Share %`, `HHI`, `Concentration` |
| Clustered bar chart | Y: `dim_origin[origin]`; X: `Sourced Shipments`; data labels on |
| Matrix | Rows: `dim_origin[origin]`; columns: `dim_product[category]`; values: `Sourced Shipments` |
| Table | `dim_product[category]`, `Sourced Shipments`, `Top Origin`, `Top Origin Share %` |

Set the market slicer to **Chile** before saving: it is the market with something to compare.
Add this note at the bottom: *Sample of shipment records. No dates, prices or comparable
quantities. Not national import statistics.*

## 5. Check your numbers

| Slicers | Sourced Shipments | Origins | Top Origin Share % | HHI |
|---|---|---|---|---|
| Nothing selected | 65 | 11 | 50.8% | 3,108 |
| Chile | 30 | 9 | 33.3% | 2,422 |
| Canada | 33 | 1 | 100.0% | 10,000 |
| Chile + Printing & writing paper | 11 | 2 | 90.9% | 8,347 |

If a number differs, look first at the relationships, then at the measures.

## 6. Publish it here

1. Save the report as `powerbi/paper_sourcing.pbix`.
2. Save a screenshot as `docs/images/dashboard.png`.
3. In the main README, replace the **Power BI report** section's first paragraph with:

   ```markdown
   ![Power BI dashboard](docs/images/dashboard.png)

   [Download the report](powerbi/paper_sourcing.pbix) (opens in Power BI Desktop).
   ```
