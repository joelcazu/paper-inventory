-- Within each market, which product categories lean on one origin?
WITH by_origin AS (
    SELECT market, category, origin, COUNT(*) AS shipments,
           SUM(COUNT(*)) OVER (PARTITION BY market, category) AS category_shipments,
           ROW_NUMBER() OVER (
               PARTITION BY market, category ORDER BY COUNT(*) DESC, origin
           ) AS position
    FROM v_paper_sourcing
    GROUP BY market, category, origin
)
SELECT market, category, category_shipments,
       origin AS top_origin,
       ROUND(100.0 * shipments / category_shipments, 1) AS top_origin_share_pct
FROM by_origin
WHERE position = 1 AND category_shipments >= 3
ORDER BY market, top_origin_share_pct DESC, category_shipments DESC;
