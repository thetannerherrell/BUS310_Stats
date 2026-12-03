-- 01_baseline_check.sql
-- Reproduces the class baseline: 16,827 completed trips, mean fare $35.93
SELECT
    COUNT(*) AS completed_trips,
    ROUND(AVG(total_fare), 2) AS mean_fare
FROM trips
WHERE status = 'completed';
