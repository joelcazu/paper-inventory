-- How concentrated is each market's sourcing?
-- HHI = sum of squared percentage shares. 10,000 means a single origin.
-- Bands follow the 2023 US Merger Guidelines, borrowed here as a rule of thumb.
WITH shares AS (
    SELECT market,
           origin,
           COUNT(*) AS shipments,
           100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY market) AS share_pct
    FROM v_paper_sourcing
    GROUP BY market, origin
)
SELECT market,
       SUM(shipments) AS shipments,
       COUNT(*) AS origins,
       ROUND(MAX(share_pct), 1) AS top_origin_share_pct,
       CAST(ROUND(SUM(share_pct * share_pct)) AS INTEGER) AS hhi,
       CASE
           WHEN SUM(share_pct * share_pct) > 1800 THEN 'High'
           WHEN SUM(share_pct * share_pct) >= 1000 THEN 'Moderate'
           ELSE 'Low'
       END AS concentration
FROM shares
GROUP BY market
HAVING SUM(shipments) >= 10          -- a score on one or two shipments means nothing
ORDER BY hhi DESC;
