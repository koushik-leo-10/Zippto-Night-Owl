SELECT COUNT(*) AS utc_raw_rows,
       SUM(CASE WHEN source_system='legacy_pos' THEN 1 ELSE 0 END) AS legacy_pos_utc_rows
FROM raw_orders
WHERE substr(created_at,-1)='Z';
