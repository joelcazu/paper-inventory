# Paper sourcing risk: where does the supply depend on one country?

[![CI](https://github.com/joelcazu/paper-inventory/actions/workflows/ci.yml/badge.svg)](https://github.com/joelcazu/paper-inventory/actions/workflows/ci.yml)

**Business question:** a buyer sees many supplier countries and assumes the supply is safe.
Is it, once you look at each product category?

I took 100 raw shipment records, cleaned and modelled them, and measured how concentrated
the sourcing is.

![Chile paper records by origin: Brazil supplies 33% overall but 91% of printing and writing paper](docs/images/chile_sourcing.png)

## What I found

1. **A diversified total can hide a dependency.** Chile's paper records come from 9 countries,
   but 10 of the 11 printing and writing paper records come from Brazil.
2. **28% of the "paper" records are not paper.** The source was a keyword search, so it caught
   *Paper Mate* pens and spices "packed in 400 paper bags". Classifying by customs (HS) code
   instead of keyword set aside 26 of the 92 unique records.
3. **One striking result is not real.** Every Canadian record comes from India. That points
   to how the sample was collected, so I don't report it as a supply risk.

**What I would recommend:** confirm the Brazil dependency on a full year of customs data by
value. If it holds, qualify a second source for printing paper first.

## What this data cannot tell you

It is a small sample with no dates, prices or comparable quantity units. It supports no claims
about trends, spending or national imports. All shares count shipment records.

## How it works

```mermaid
flowchart LR
    A[Excel workbook] --> B[Clean and classify<br>Python, pandas]
    B --> C[(Star schema<br>SQLite)]
    C --> D[Business questions<br>SQL]
    C --> E[Interactive report<br>Power BI]
    D --> F[Notebook and chart]
```

| Skill | Where to look |
|---|---|
| Data cleaning | [`clean.py`](src/paper_imports/clean.py): duplicates, a missing code recovered from free text, a report of every change |
| Data modelling | [`schema.sql`](sql/schema.sql): fact and dimension tables with foreign keys |
| SQL | [`sql/analysis`](sql/analysis): window functions, CTEs, concentration index |
| BI | [`powerbi`](powerbi): star-schema model, DAX measures, interactive report |
| Testing | [`tests`](tests): run automatically on every push |
| Storytelling | [`analysis.ipynb`](notebooks/analysis.ipynb): the analysis step by step |

## Power BI report

An interactive report: filter by market and category to see which country each paper category
leans on. To open it, download the repository, open `powerbi/paper_sourcing.pbip` in a recent
Power BI Desktop (free, Windows) and select **Refresh**.

It is saved as a Power BI project, so the
[data model and DAX measures](powerbi/paper_sourcing.SemanticModel/definition/tables/fact_shipment.tmdl)
can be read here as text.

## Run it yourself

Needs Python 3.10 or later.

```bash
git clone https://github.com/joelcazu/paper-inventory.git
cd paper-inventory
pip install -e ".[dev]"
python -m paper_imports   # rebuilds the database, Power BI tables and chart
pytest
```

## Choices worth explaining

- **Exact duplicates are removed (8 rows).** With no shipment ID I can't prove they are
  errors, so 3 near-matches with different wording are kept and reported.
- **The database is rebuilt on each run.** An earlier version appended, so running it five
  times stored 500 rows instead of 100. A test now prevents that.
- **HHI bands follow the 2023 US Merger Guidelines** (above 1,800 is high). They were written
  for market competition, so here they are only a rule of thumb.

Data: sample of shipment records from [Volza](https://www.volza.com/p/paper/import/import-in-canada/).
