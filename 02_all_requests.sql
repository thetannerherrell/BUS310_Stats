-- 02_all_requests.sql
-- Stream A: All 20,000 Ride Requests (Used for Branch 3: Cancellations)
SELECT
    t.trip_id,
    t.status,
    lp.zone_type AS pickup_zone,
    ld.zone_type AS dropoff_zone,
    lp.city AS city,
    CASE
        WHEN lp.zone_type = 'airport' OR ld.zone_type = 'airport' THEN 'Airport'
        ELSE 'Non-Airport'
    END AS is_airport,
    c.cancelled_by,
    c.reason AS cancel_reason
FROM trips t
JOIN locations lp ON t.pickup_location_id = lp.location_id
JOIN locations ld ON t.dropoff_location_id = ld.location_id
LEFT JOIN cancellations c ON t.trip_id = c.trip_id;
