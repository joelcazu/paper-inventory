-- The source was a search for "paper". How much of it is really paper, per market?
SELECT market,
       COUNT(*) AS records,
       SUM(product_type = 'Paper') AS paper_records,
       SUM(product_type = 'Not paper') AS not_paper_records,
       ROUND(100.0 * SUM(product_type = 'Not paper') / COUNT(*), 1) AS not_paper_pct
FROM v_shipment
GROUP BY market
ORDER BY records DESC;
