SELECT COUNT(*) AS duplicate_rows_removed,
       SUM(CASE WHEN disposition='exact_duplicate' THEN 1 ELSE 0 END) AS exact_rows,
       SUM(CASE WHEN disposition='equivalent_order_id' THEN 1 ELSE 0 END) AS equivalent_rows
FROM dispositions
WHERE disposition IN ('exact_duplicate','equivalent_order_id');
