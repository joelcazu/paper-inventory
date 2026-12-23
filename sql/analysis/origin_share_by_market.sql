-- Which countries supply each market, and how much of its sample do they represent?
SELECT market,
       origin,
       COUNT(*) AS shipments,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY market), 1) AS share_pct,
       RANK() OVER (PARTITION BY market ORDER BY COUNT(*) DESC) AS supplier_rank
FROM v_paper_sourcing
GROUP BY market, origin
ORDER BY market, shipments DESC, origin;
