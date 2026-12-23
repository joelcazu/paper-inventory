-- Star schema: one row per shipment, described by product and country dimensions.
CREATE TABLE dim_country (
    country_key INTEGER PRIMARY KEY,
    country     TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_product (
    product_key  INTEGER PRIMARY KEY,
    hs_code      TEXT NOT NULL UNIQUE,   -- text keeps leading zeros
    product_type TEXT NOT NULL CHECK (product_type IN ('Paper', 'Not paper', 'Unclassified')),
    category     TEXT NOT NULL
);

CREATE TABLE fact_shipment (
    shipment_key INTEGER PRIMARY KEY,
    product_key  INTEGER NOT NULL REFERENCES dim_product (product_key),
    origin_key   INTEGER NOT NULL REFERENCES dim_country (country_key),
    market_key   INTEGER NOT NULL REFERENCES dim_country (country_key),
    quantity     REAL,                   -- mixed, unlabelled units: never add these up
    description  TEXT NOT NULL,
    shipper      TEXT,
    consignee    TEXT
);

CREATE VIEW v_shipment AS
SELECT f.shipment_key, p.hs_code, p.product_type, p.category,
       o.country AS origin, m.country AS market, f.quantity, f.description
FROM fact_shipment f
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_country o ON o.country_key = f.origin_key
JOIN dim_country m ON m.country_key = f.market_key;

-- The base for every sourcing question: real paper products with a known origin.
CREATE VIEW v_paper_sourcing AS
SELECT * FROM v_shipment
WHERE product_type = 'Paper' AND origin <> 'Unknown';
